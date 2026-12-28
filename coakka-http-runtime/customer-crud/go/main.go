// Customer API served by CoAkka HTTP Runtime. SQLite owns the local data only.
package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"strings"
	"syscall"
	"unicode/utf8"

	http "github.com/phuong-tran/coakka-http-runtime-go/v2"
)

const path = "/customers/{id}"

var idPattern = regexp.MustCompile("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")

func customerID() (string, error) {
	var id [16]byte
	if _, err := rand.Read(id[:]); err != nil {
		return "", err
	}
	id[6] = id[6]&0x0f | 0x40
	id[8] = id[8]&0x3f | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:]), nil
}

func readName(request *http.Request) string {
	body := request.Bytes()
	var fields map[string]json.RawMessage
	var name string
	if !utf8.Valid(body) || json.Unmarshal(body, &fields) != nil || json.Unmarshal(fields["name"], &name) != nil {
		return ""
	}
	name = strings.TrimSpace(name)
	// Reject lossy input, including replacement runes from unpaired JSON surrogates.
	if len(name) > 80 || strings.ContainsAny(name, "\x00\ufffd") {
		return ""
	}
	return name
}

func reply(status uint32, value any, extra ...http.Header) (http.Response, error) {
	data, err := json.Marshal(value)
	if err != nil {
		return http.Response{}, err
	}
	fields := append([]http.Header{{Name: "content-type", Value: "application/json"}}, extra...)
	headers, err := http.NewHeaders(fields...)
	if err != nil {
		return http.Response{}, err
	}
	return http.NewResponse(status, headers, data)
}

func problem(status uint32, message string) (http.Response, error) {
	return reply(status, map[string]string{"error": message})
}

func withID(handler func(string, *http.Request) (http.Response, error)) http.Handler {
	return func(req *http.Request) (http.Response, error) {
		for _, p := range req.PathParameters {
			if p.Name == "id" && idPattern.MatchString(p.EncodedValue) {
				response, err := handler(p.EncodedValue, req)
				if errors.Is(err, sql.ErrNoRows) {
					return problem(404, "customer_not_found")
				}
				return response, err
			}
		}
		return problem(400, "invalid_id")
	}
}

func routes(builder *http.Builder, store *repository) {
	builder.Get("/customers", func(*http.Request) (http.Response, error) {
		items, err := store.list()
		if err != nil {
			return http.Response{}, err
		}
		return reply(200, items)
	})
	builder.Post("/customers", func(req *http.Request) (http.Response, error) {
		name := readName(req)
		if name == "" {
			return problem(400, "invalid_name")
		}
		id, err := customerID()
		if err != nil {
			return http.Response{}, err
		}
		item := customer{ID: id, Name: name}
		if err := store.insert(item); err != nil {
			return http.Response{}, err
		}
		return reply(201, item, http.Header{Name: "location", Value: "/customers/" + id})
	})
	builder.Get(path, withID(func(id string, _ *http.Request) (http.Response, error) {
		item, err := store.find(id)
		if err != nil {
			return http.Response{}, err
		}
		return reply(200, item)
	}))
	builder.Put(path, withID(func(id string, req *http.Request) (http.Response, error) {
		item := customer{ID: id, Name: readName(req)}
		if item.Name == "" {
			return problem(400, "invalid_name")
		}
		if err := store.update(item); err != nil {
			return http.Response{}, err
		}
		return reply(200, item)
	}))
	builder.Delete(path, withID(func(id string, _ *http.Request) (http.Response, error) {
		if err := store.remove(id); err != nil {
			return http.Response{}, err
		}
		return http.Empty(204)
	}))
}

func run() error {
	port := flag.Uint("port", 8080, "listener port (0 selects a free port)")
	file := flag.String("db", "", "optional SQLite database path")
	flag.Parse()
	if *port > 65535 {
		return errors.New("port must fit in 16 bits")
	}

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, os.Interrupt, syscall.SIGTERM)
	defer signal.Stop(stop)
	store, err := openRepository(*file)
	if err != nil {
		return err
	}
	limits := http.DefaultLimits()
	limits.MaxRequestBodyBytes = 4096
	builder := http.NewBuilder().Listen("127.0.0.1", uint16(*port)).Limits(limits)
	if web := os.Getenv("CUSTOMER_WEB"); web != "" {
		builder.StaticMount(http.StaticMount{
			URLPrefix: "/app", RootPath: filepath.Join(web, "app"),
			IndexFile: "index.html", HasIndexFile: true,
			SPAFallbackFile: "index.html", HasSPAFallbackFile: true,
			CacheControl: "no-cache", HasCacheControl: true,
		})
		builder.StaticMount(http.StaticMount{
			URLPrefix: "/assets", RootPath: filepath.Join(web, "assets"),
			CacheControl: "public, max-age=31536000, immutable", HasCacheControl: true,
		})
	}
	routes(builder, store)
	service, err := builder.Start()
	if err != nil {
		return errors.Join(err, store.db.Close())
	}

	bound, err := service.Port()
	if err == nil {
		fmt.Printf("READY http://127.0.0.1:%d\n", bound)
		<-stop
	}
	// Keep the database available while in-flight handlers finish.
	if closeErr := service.Close(); closeErr != nil {
		return errors.Join(err, closeErr)
	}
	return errors.Join(err, store.db.Close())
}

func main() {
	if err := run(); err != nil {
		log.Fatal(err)
	}
	fmt.Println("STOPPED")
}
