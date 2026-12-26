// Command operations serves a loopback file desk or a mutual TLS status route.
package main

import (
	"bufio"
	"bytes"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"sync"
	"time"

	http "github.com/phuong-tran/coakka-http-runtime-go/v2"
)

type slot struct {
	mu     sync.Mutex
	filled bool
	data   []byte
}

func (s *slot) upload(req *http.Request) (http.Response, error) {
	// Only retain an application-owned copy after returning the request.
	data := bytes.Clone(req.Bytes())
	s.mu.Lock()
	s.filled, s.data = true, data
	s.mu.Unlock()
	return http.Empty(204)
}

func (s *slot) download(_ *http.Request) (http.Response, error) {
	s.mu.Lock()
	filled, data := s.filled, s.data
	s.mu.Unlock()
	if !filled {
		return http.Empty(404)
	}
	return http.Bytes(200, data)
}

func text(value string) http.Handler {
	return func(_ *http.Request) (http.Response, error) { return http.Text(200, value) }
}

func events(_ *http.Request) (http.Response, error) {
	return http.NewSSEResponse(http.Headers{}, func(writer *http.SSEWriter) error {
		return writer.Write(http.SSEEvent{Data: []byte("ready")})
	})
}

func echo(_ *http.Request) (http.Response, error) {
	return http.NewWebSocketResponse("", func(session *http.WebSocketSession, event http.SocketEvent) error {
		if event.Kind == http.WebSocketText {
			return session.SendText(string(event.Data))
		}
		return nil
	})
}

func desk(root string, port uint16) (*http.Service, error) {
	limits := http.DefaultLimits()
	limits.MaxConnections = 2
	limits.MaxRequestBodyBytes = 4096
	file := &slot{}
	target := http.OutboundTarget{Name: "origin", Generation: 1, Endpoints: []http.OutboundEndpoint{{
		NodeID: "loopback", ConnectHost: "127.0.0.1", ConnectPort: port,
		HTTPAuthority: fmt.Sprintf("127.0.0.1:%d", port),
	}}}
	return http.NewBuilder().Listen("127.0.0.1", 0).Limits(limits).
		Inspection(http.InspectionOptions{RuntimeInstanceID: 1, RuntimeGeneration: 1,
			BearerFile: filepath.Join(root, "inspect.token"), AllowPlaintextLoopback: true}).
		Monitor(http.MonitorOptions{Collection: http.MonitorAggregatesAndEvents, EventCapacity: 32, MaxEventsPerRead: 8,
			AggregateCategories: http.MonitorCategoryLifecycle | http.MonitorCategoryExchange,
			EventCategories:     http.MonitorCategoryLifecycle}).
		StaticMount(http.StaticMount{URLPrefix: "/app", RootPath: filepath.Join(root, "public"), HasIndexFile: true, IndexFile: "index.html"}).
		OutboundTarget(target).
		Get("/version", text("v1")).Get("/api/status", text("online")).
		Put("/upload", file.upload).Get("/download", file.download).
		Get("/events", events).WebSocket("/socket", echo).Start()
}

func fetch(service *http.Service) error {
	call, err := service.SubmitOutbound(http.ClientRequest{LogicalTarget: "origin", Method: "GET", Target: "/source", TimeoutMillis: 3000})
	if err != nil {
		return err
	}
	result, err := service.TakeOutbound(5 * time.Second)
	if err != nil {
		return err
	}
	if result == nil || result.Call != call {
		return errors.New("missing or unmatched origin result")
	}
	switch result.Reason {
	case http.OutboundProviderFailure, http.OutboundDeadlineExceeded:
		fmt.Println("Origin failure", result.Reason)
		fmt.Println("FETCH failed")
	case http.OutboundResponse:
		if result.ResponseStatus != 200 || string(result.ResponseBody) != "origin" {
			return errors.New("unexpected origin response")
		}
		fmt.Println("FETCH origin")
	default:
		return fmt.Errorf("unexpected outbound reason %v", result.Reason)
	}
	return nil
}

func operate(service *http.Service, lines *bufio.Scanner) error {
	routes, err := service.Routes()
	if err != nil {
		return err
	}
	// Capture the version route's initial revision, even for repeated switches.
	change := http.RebindRequest{RouteID: 1, ExpectedRouteGeneration: routes.RouteGeneration, NewHandlerBindingID: 100}
	for _, route := range routes.Routes {
		if route.RouteID == change.RouteID {
			change.ExpectedBindingRevision = route.BindingRevision
		}
	}
	if err := service.PrepareHandler(100, text("v2")); err != nil {
		return err
	}
	for lines.Scan() {
		switch lines.Text() {
		case "stop":
			return nil
		case "fetch":
			if err := fetch(service); err != nil {
				return err
			}
		case "stats":
			health, err := service.Health()
			if err != nil {
				return err
			}
			snapshot, err := service.MonitorSnapshot()
			if err != nil {
				return err
			}
			if !health.Ready || !snapshot.Collecting {
				return errors.New("service or monitoring unavailable")
			}
			fmt.Println("Admitted", snapshot.InboundAdmittedRequests)
			fmt.Println("STATS ready")
		case "switch":
			change.ActivationID++
			outcome, err := service.RebindHandler(change)
			if err != nil {
				return err
			}
			switch {
			case outcome.Code == http.RebindApplied && outcome.Changed:
				fmt.Println("SWITCHED")
			case outcome.Code == http.RebindBindingRevisionMismatch && !outcome.Changed:
				fmt.Println("STALE")
			default:
				return fmt.Errorf("unexpected rebind code %d", outcome.Code)
			}
		default:
			return errors.New("expected fetch, stats, switch or stop")
		}
	}
	return lines.Err()
}

func credentials(root, folder string, generation uint64) http.Listener {
	return http.Listener{BindAddress: "127.0.0.1", Security: http.SecurityMutualTLS, Protocol: http.ProtocolHTTP11,
		CredentialID: "desk", CredentialGeneration: generation,
		CertificateChainFile: filepath.Join(root, folder, "server.pem"), PrivateKeyFile: filepath.Join(root, folder, "server.key"),
		TrustRootsFile: filepath.Join(root, folder, "ca.pem")}
}

func rotate(service *http.Service, root string, lines *bufio.Scanner) error {
	for lines.Scan() {
		if lines.Text() == "stop" {
			return nil
		}
		if lines.Text() != "rotate" {
			return errors.New("expected rotate or stop")
		}
		next := credentials(root, "b", 2)
		outcome, err := service.ReloadTLS(http.TLSReloadRequest{Security: next.Security, ExpectedGeneration: 1,
			CredentialGeneration: next.CredentialGeneration, CredentialID: next.CredentialID, CertificateChainFile: next.CertificateChainFile,
			PrivateKeyFile: next.PrivateKeyFile, TrustRootsFile: next.TrustRootsFile})
		if err != nil {
			return err
		}
		if !outcome.Changed {
			return fmt.Errorf("rotation refused: %v", outcome.Reason)
		}
		fmt.Println("ROTATED")
	}
	return lines.Err()
}

func run(args []string) (err error) {
	var service *http.Service
	scheme := "http"
	switch {
	case len(args) == 3 && args[0] == "serve":
		port, errParse := strconv.ParseUint(args[2], 10, 16)
		if errParse != nil || port == 0 {
			return errors.New("invalid upstream port")
		}
		service, err = desk(args[1], uint16(port))
	case len(args) == 2 && args[0] == "secure":
		scheme = "https"
		service, err = http.NewBuilder().Listener(credentials(args[1], "a", 1)).Get("/api/status", text("online")).Start()
	default:
		return errors.New("use serve ROOT UPSTREAM_PORT or secure ROOT")
	}
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, service.Close()) }()
	port, err := service.Port()
	if err != nil {
		return err
	}
	fmt.Printf("READY %s://127.0.0.1:%d\n", scheme, port)
	lines := bufio.NewScanner(os.Stdin)
	if args[0] == "secure" {
		return rotate(service, args[1], lines)
	}
	return operate(service, lines)
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println("STOPPED")
}
