// The store and inventory service can run together or as separate processes.
package main

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"strconv"
	"time"

	coakka "github.com/phuong-tran/coakka-runtime-go/v3"
)

const (
	target  = "inventory.stock"
	address = "127.0.0.1"
	timeout = 3 * time.Second
)

func lookup(payload []byte) []byte {
	if string(payload) == "sku:tea" {
		return []byte("available:7")
	}
	return []byte("unknown-sku")
}

func slowLookup(payload []byte) []byte {
	fmt.Println("HANDLING")
	time.Sleep(1200 * time.Millisecond)
	return lookup(payload)
}

func serve(port uint16, slow bool) (err error) {
	host, err := coakka.StartRuntimeHost(coakka.ConnectorStartSpec{
		SystemName: "stock-demo", NodeID: "stock-worker",
		Routes:  []coakka.RouteSpec{coakka.LocalRouteDefault(target)},
		Network: coakka.NetworkNode(address, port, address, port),
	}, "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, host.Close()) }()
	handler := lookup
	if slow {
		handler = slowLookup
	}
	if err = host.RegisterPayloadHandler(target, handler); err != nil {
		return err
	}
	accepted, err := host.NetworkConfig()
	if err != nil {
		return err
	}
	fmt.Printf("READY %s:%d\n", accepted.BindHost, accepted.BindPort)
	input := bufio.NewScanner(os.Stdin)
	input.Scan()
	return input.Err()
}

func checkFailure(host *coakka.RuntimeHost, mode string) error {
	destination, limit := target, timeout
	switch mode {
	case "miss":
		destination = "inventory.missing"
	case "deadline":
		limit = 350 * time.Millisecond
	}
	_, err := host.AskPayload("store", destination, []byte("sku:tea"), limit, coakka.DeliveryHintRouterDefault)
	if err == nil {
		return errors.New("unexpected stock reply")
	}
	var dead *coakka.DeadletterError
	if errors.As(err, &dead) {
		reason := dead.Deadletter.Reason
		fmt.Println("Deadletter", reason)
		switch mode {
		case "miss":
			if reason == coakka.DeadletterReasonRouteMiss {
				return nil
			}
		case "unavailable":
			if reason == coakka.DeadletterReasonEndpointUnavailable || reason == coakka.DeadletterReasonTransportSendFailed || reason == coakka.DeadletterReasonRemoteReplyTimeout {
				return nil
			}
		case "deadline":
			if reason == coakka.DeadletterReasonRemoteReplyTimeout {
				return nil
			}
		}
	}
	var status *coakka.CoreStatusError
	if mode != "miss" && errors.As(err, &status) && status.Status == coakka.COAKKAErrWouldBlock {
		fmt.Println(status)
		return nil
	}
	return err
}

func call(mode string, port uint16) (err error) {
	spec := coakka.ConnectorStartSpec{
		SystemName: "stock-demo", NodeID: "stock-client",
		Routes: []coakka.RouteSpec{coakka.LocalRouteDefault(target)},
	}
	if port != 0 {
		spec.Network = coakka.OutboundOnlyNetwork()
		spec.Routes = []coakka.RouteSpec{{
			Target: target, Strategy: coakka.RouteStrategySingleOwner,
			Endpoints: []coakka.EndpointSpec{{Host: address, Port: uint32(port), Weight: 1}},
		}}
	}
	host, err := coakka.StartRuntimeHost(spec, "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, host.Close()) }()
	if port == 0 {
		if err = host.RegisterPayloadHandler(target, lookup); err != nil {
			return err
		}
	}
	if mode != "local" && mode != "client" {
		return checkFailure(host, mode)
	}
	items := []struct{ sku, expected string }{{"sku:tea", "available:7"}, {"sku:ink", "unknown-sku"}}
	for _, item := range items {
		reply, err := host.AskPayload("store", target, []byte(item.sku), timeout, coakka.DeliveryHintRouterDefault)
		if err != nil {
			return err
		}
		if string(reply) != item.expected {
			return fmt.Errorf("unexpected reply for %s: %q", item.sku, reply)
		}
		fmt.Println(item.sku, string(reply))
	}
	return nil
}

func run(args []string) error {
	usage := errors.New("choose local, miss, or worker|slow-worker|client|unavailable|deadline PORT")
	if len(args) < 1 {
		return usage
	}
	mode := args[0]
	var port uint16
	switch mode {
	case "local", "miss":
		if len(args) != 1 {
			return usage
		}
	case "worker", "slow-worker", "client", "unavailable", "deadline":
		if len(args) != 2 {
			return usage
		}
		value, err := strconv.ParseUint(args[1], 10, 16)
		if err != nil || value == 0 {
			return usage
		}
		port = uint16(value)
	default:
		return usage
	}
	if mode == "worker" || mode == "slow-worker" {
		if err := serve(port, mode == "slow-worker"); err != nil {
			return err
		}
		fmt.Println("STOPPED")
		return nil
	}
	if err := call(mode, port); err != nil {
		return err
	}
	if mode == "local" || mode == "client" {
		fmt.Println("PASS stock")
	} else {
		fmt.Println("PASS", mode)
	}
	return nil
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
