// The Stock API joins three independent CoAkka products in one application.
package main

import (
	"crypto/rand"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"time"

	web "github.com/phuong-tran/coakka-http-runtime-go/v2"
	logger "github.com/phuong-tran/coakka-logger-go"
	runtime "github.com/phuong-tran/coakka-runtime-go/v3"
)

const (
	target            = "inventory.lookup"
	missingTarget     = "inventory.missing"
	category          = "stock.lookup"
	correlationHeader = "x-correlation-id"
	bodyLimit         = 64
)

// package.sh records the filename only. A regular go run uses the module's
// normal lookup. A packaged program can move with its libraries.
var packagedLogger string

func startLogger() (*logger.Logger, error) {
	var library string
	if packagedLogger != "" {
		executable, err := os.Executable()
		if err != nil {
			return nil, err
		}
		executable, err = filepath.EvalSymlinks(executable)
		if err != nil {
			return nil, err
		}
		library = filepath.Join(filepath.Dir(executable), packagedLogger)
	}
	return logger.Start(logger.LoggerSpec{
		SystemName: "stock-api", QueueCapacity: 2, CategoryCapacity: 64,
		MessageCapacity: 256, MinLevel: logger.LevelInfo,
	}, library)
}

func lookup(sku []byte) []byte {
	if string(sku) == "tea" {
		return []byte("7")
	}
	return []byte("unknown")
}

type stockRecord struct {
	RequestID string `json:"requestId"`
	Status    int    `json:"status"`
}

func requestID() (string, error) {
	var id [16]byte
	if _, err := rand.Read(id[:]); err != nil {
		return "", err
	}
	id[6] = id[6]&0x0f | 0x40
	id[8] = id[8]&0x3f | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:]), nil
}

// Only the application knows how to turn a worker reply into an HTTP status.
func ask(host *runtime.RuntimeHost, destination string, sku []byte) (int, []byte, error) {
	body, err := host.AskPayload("stock-api", destination, sku, time.Second, runtime.DeliveryHintRouterDefault)
	if err == nil {
		if string(body) == "unknown" {
			return http.StatusNotFound, body, nil
		}
		return http.StatusOK, body, nil
	}
	var dead *runtime.DeadletterError
	var status *runtime.CoreStatusError
	routeMiss := errors.As(err, &dead) && dead.Deadletter != nil &&
		dead.Deadletter.Reason == runtime.DeadletterReasonRouteMiss &&
		dead.Deadletter.GetOriginalEnvelope().GetTarget() == destination
	unavailable := errors.As(err, &status) && status.Status == runtime.COAKKAErrWouldBlock
	if routeMiss || unavailable {
		return http.StatusServiceUnavailable, []byte("unavailable"), nil
	}
	return 0, nil, err
}

func stockHandler(host *runtime.RuntimeHost, log *logger.Logger, destination string) web.Handler {
	return func(req *web.Request) (web.Response, error) {
		id, err := requestID()
		if err != nil {
			return web.Response{}, err
		}
		status, body, err := ask(host, destination, req.Bytes())
		if err != nil {
			return web.Response{}, err
		}
		message, err := json.Marshal(stockRecord{id, status})
		if err != nil {
			return web.Response{}, err
		}

		// A full queue costs one record. Keep the worker's reply intact.
		_, accepted, err := log.Info(category, string(message))
		if err != nil {
			var failure *logger.StatusError
			if !errors.As(err, &failure) || failure.Status != logger.StatusQueueFull {
				return web.Response{}, err
			}
		} else if !accepted {
			return web.Response{}, errors.New("unexpected INFO filter")
		}
		headers, err := web.NewHeaders(
			web.Header{Name: correlationHeader, Value: id},
			web.Header{Name: "content-type", Value: "text/plain"},
		)
		if err != nil {
			return web.Response{}, err
		}
		return web.NewResponse(uint32(status), headers, body)
	}
}

func run(failures bool) (err error) {
	log, err := startLogger()
	if err != nil {
		return err
	}
	host, err := runtime.StartRuntimeHost(runtime.ConnectorStartSpec{
		SystemName: "shop", NodeID: "local-shop",
		Routes: []runtime.RouteSpec{runtime.LocalRouteDefault(target)},
	}, "")
	if err != nil {
		return errors.Join(err, log.Close())
	}

	// Keep both dependencies alive until HTTP has released every handler.
	var service *web.Service
	var expected []stockRecord
	defer func() {
		if service != nil {
			closeErr := service.Close()
			var failure *web.CloseError
			if errors.As(closeErr, &failure) && failure.RuntimeRetained {
				// Retry on this owner. Never tear down dependencies under a live handler.
				retry := service.Close()
				if errors.As(retry, &failure) && failure.RuntimeRetained {
					err = errors.Join(err, closeErr, retry)
					return
				}
				closeErr = errors.Join(closeErr, retry)
			}
			err = errors.Join(err, closeErr, service.PollError())
			if err == nil {
				err = checkRecords(log, expected, failures)
			}
		}
		err = errors.Join(err, host.Close(), log.Close())
	}()
	if err = host.RegisterPayloadHandler(target, lookup); err != nil {
		return err
	}
	builder := web.NewBuilder().Listen("127.0.0.1", 0).
		Limits(web.Limits{MaxRequestBodyBytes: bodyLimit}).
		Post("/stock", stockHandler(host, log, target))
	if failures {
		builder.Post("/stock/missing", stockHandler(host, log, missingTarget))
	}
	service, err = builder.Start()
	if err != nil {
		var start *web.StartError
		if errors.As(err, &start) && start.RetainedRuntime != nil {
			return errors.Join(err, start.RetainedRuntime.Close())
		}
		return err
	}
	port, err := service.Port()
	if err != nil {
		return err
	}
	expected, err = exercise(port, log, failures)
	if err != nil {
		return err
	}
	return checkDelivery(host, failures)
}

func main() {
	if len(os.Args) > 2 || (len(os.Args) == 2 && os.Args[1] != "--failures") {
		fmt.Fprintln(os.Stderr, "Usage: stock-api-go [--failures]")
		os.Exit(2)
	}
	if err := run(len(os.Args) == 2); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
