// This loopback client checks the same two scenarios as the other Stock API samples.
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"

	logger "github.com/phuong-tran/coakka-logger-go"
	runtime "github.com/phuong-tran/coakka-runtime-go/v3"
)

type stockClient struct {
	baseURL string
	client  http.Client
	seen    map[string]bool
}

func (c *stockClient) post(path, sku string, want int, body string) (stockRecord, error) {
	response, err := c.client.Post(c.baseURL+path, "text/plain", strings.NewReader(sku))
	if err != nil {
		return stockRecord{}, err
	}
	data, err := io.ReadAll(io.LimitReader(response.Body, 1024))
	if err = errors.Join(err, response.Body.Close()); err != nil {
		return stockRecord{}, err
	}
	if response.Proto != "HTTP/1.1" || response.StatusCode != want || string(data) != body {
		return stockRecord{}, fmt.Errorf("expected %d %q, received %s %d %q", want, body, response.Proto, response.StatusCode, data)
	}
	ids := response.Header.Values(correlationHeader)
	if want == http.StatusRequestEntityTooLarge {
		if len(ids) != 0 {
			return stockRecord{}, errors.New("rejected body reached the handler")
		}
		fmt.Println("HTTP oversized 413")
		return stockRecord{}, nil
	}
	if len(ids) != 1 || ids[0] == "" || c.seen[ids[0]] {
		return stockRecord{}, fmt.Errorf("invalid correlation IDs %v", ids)
	}
	c.seen[ids[0]] = true
	fmt.Printf("HTTP %s %d %s %s\n", sku, response.StatusCode, data, ids[0])
	return stockRecord{ids[0], response.StatusCode}, nil
}

func exercise(port uint16, log *logger.Logger, failures bool) ([]stockRecord, error) {
	c := stockClient{
		baseURL: fmt.Sprintf("http://127.0.0.1:%d", port),
		client:  http.Client{Transport: &http.Transport{}, Timeout: 4 * time.Second},
		seen:    make(map[string]bool),
	}
	defer c.client.CloseIdleConnections()
	if failures {
		oversized := strings.Repeat("x", bodyLimit+1)
		if _, err := c.post("/stock", oversized, 413, "request body too large\n"); err != nil {
			return nil, err
		}
		missing, err := c.post("/stock/missing", "tea", 503, "unavailable")
		if err != nil {
			return nil, err
		}
		recovery, err := c.post("/stock", "tea", 200, "7")
		if err != nil {
			return nil, err
		}
		return []stockRecord{missing, recovery}, nil
	}
	first, err := c.post("/stock", "tea", 200, "7")
	if err != nil {
		return nil, err
	}
	second, err := c.post("/stock", "ink", 404, "unknown")
	if err != nil {
		return nil, err
	}
	if _, err = c.post("/stock", "tea", 200, "7"); err != nil {
		return nil, err
	}
	// Wait until the third reply before freeing the first slot.
	if err = readRecord(log, first); err != nil {
		return nil, err
	}
	fourth, err := c.post("/stock", "tea", 200, "7")
	if err != nil {
		return nil, err
	}
	return []stockRecord{second, fourth}, nil
}

func readRecord(log *logger.Logger, want stockRecord) error {
	entry, err := log.Poll()
	if err != nil {
		return err
	}
	if entry == nil || entry.Category != category {
		return fmt.Errorf("expected stock record for %s", want.RequestID)
	}
	var got stockRecord
	if err = json.Unmarshal([]byte(entry.Message), &got); err != nil {
		return err
	}
	if got != want {
		return fmt.Errorf("expected log %+v, got %+v", want, got)
	}
	fmt.Println("LOG", entry.Message)
	return nil
}

func checkRecords(log *logger.Logger, expected []stockRecord, failures bool) error {
	for _, entry := range expected {
		if err := readRecord(log, entry); err != nil {
			return err
		}
	}
	stats, err := log.Stats()
	if err != nil {
		return err
	}
	var emitted, dropped uint64 = 3, 1
	if failures {
		emitted, dropped = 2, 0
	}
	if stats.QueueDepth != 0 || stats.QueueHighWatermark != 2 || stats.EmittedCount != emitted ||
		stats.DeliveredCount != emitted || stats.DroppedCount != dropped {
		return fmt.Errorf("unexpected Logger counters %+v", stats)
	}
	fmt.Printf("Logger emitted=%d delivered=%d dropped=%d\n", stats.EmittedCount, stats.DeliveredCount, stats.DroppedCount)
	return nil
}

func checkDelivery(host *runtime.RuntimeHost, failures bool) error {
	stats, err := host.Stats()
	if err != nil {
		return err
	}
	client := host.ClientStats()
	// A 503 alone cannot prove the missing route caused the failure.
	misses, replies := 0, 4
	if failures {
		misses, replies = 1, 1
	}
	if stats.RouteMissCount != uint64(misses) || client.MatchedResponses != replies ||
		client.MatchedDeadletters != misses || client.PendingRequests != 0 {
		return fmt.Errorf("unexpected route misses %d or client counters %+v", stats.RouteMissCount, client)
	}
	return nil
}
