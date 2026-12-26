// Warehouse workers and callers use the same target in every language.
package main

import (
	"bufio"
	"errors"
	"fmt"
	rt "github.com/phuong-tran/coakka-runtime-go/v3"
	"net"
	"os"
	"strconv"
	"time"
)

const (
	target   = "warehouse.bin"
	notice   = "stock.changed:tea:7"
	loopback = "127.0.0.1"
)

func worker(host string, port uint16, label string) (err error) {
	service, err := rt.StartRuntimeHost(rt.ConnectorStartSpec{
		SystemName: "warehouse-demo", NodeID: "bin-" + label,
		Routes:  []rt.RouteSpec{rt.LocalRouteDefault(target)},
		Network: rt.NetworkNode(host, port, host, port),
	}, "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, service.Close()) }()
	err = service.RegisterPayloadHandler(target, func(data []byte) []byte {
		switch string(data) {
		case "locate":
			return []byte(label)
		case notice:
			fmt.Println("RECEIVED", notice)
			return []byte("recorded")
		default:
			return []byte("unknown")
		}
	})
	if err != nil {
		return err
	}
	accepted, err := service.NetworkConfig()
	if err != nil {
		return err
	}
	fmt.Printf("READY %s:%d\n", accepted.BindHost, accepted.BindPort)
	input := bufio.NewScanner(os.Stdin)
	input.Scan()
	return input.Err()
}

func routes(host string, ports ...uint16) []rt.RouteSpec {
	strategy := rt.RouteStrategySingleOwner
	if len(ports) > 1 {
		strategy = rt.RouteStrategyWeightedRoundRobin
	}
	endpoints := make([]rt.EndpointSpec, 0, len(ports))
	for _, port := range ports {
		endpoints = append(endpoints, rt.EndpointSpec{Host: host, Port: uint32(port), Weight: 1})
	}
	return []rt.RouteSpec{{Target: target, Strategy: strategy, Endpoints: endpoints}}
}

func locate(client *rt.RuntimeHost) (string, error) {
	reply, err := client.AskPayload("store", target, []byte("locate"), 3*time.Second, rt.DeliveryHintRouterDefault)
	if err != nil {
		return "", err
	}
	value := string(reply)
	if value != "A" && value != "B" {
		return "", fmt.Errorf("unexpected location %q", value)
	}
	fmt.Println("BIN", value)
	return value, nil
}

func requireBin(client *rt.RuntimeHost, want string) error {
	value, err := locate(client)
	if err != nil {
		return err
	}
	if value != want {
		return fmt.Errorf("wanted %s got %s", want, value)
	}
	return nil
}

func reload(client *rt.RuntimeHost, initial []rt.RouteSpec, other uint16) error {
	if err := requireBin(client, "A"); err != nil {
		return err
	}
	if err := client.ApplySnapshot(2, routes(loopback, other), "store", 2); err != nil {
		return err
	}
	if err := requireBin(client, "B"); err != nil {
		return err
	}
	// Replay an older generation with a fresh control sequence number.
	const staleGeneration = -4
	err := client.ApplySnapshot(1, initial, "store", 3)
	var status *rt.CoreStatusError
	if !errors.As(err, &status) || status.Status != staleGeneration {
		return fmt.Errorf("expected stale generation refusal, got %v", err)
	}
	fmt.Println("Old snapshot refused", status.Status)
	return requireBin(client, "B")
}

func call(mode, host string, port, other uint16) (err error) {
	initial := routes(host, port)
	if mode == "replicas" {
		initial = routes(host, port, other)
	}
	client, err := rt.StartRuntimeHost(rt.ConnectorStartSpec{
		SystemName: "warehouse-demo", NodeID: "store-client", Routes: initial,
		Network: rt.OutboundOnlyNetwork(),
	}, "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, client.Close()) }()
	switch mode {
	case "publish":
		// This notification requires a receipt from the application.
		reply, err := client.AskPayload("store", target, []byte(notice), 3*time.Second, rt.DeliveryHintRouterDefault)
		if err != nil {
			return err
		}
		if string(reply) != "recorded" {
			return errors.New("notification missing receipt")
		}
	case "client":
		_, err = locate(client)
	case "replicas":
		count := 0
		for i := 0; i < 4; i++ {
			label, err := locate(client)
			if err != nil {
				return err
			}
			if label == "A" {
				count++
			}
		}
		if count != 2 {
			return errors.New("expected two replies per replica")
		}
	case "reload":
		return reload(client, initial, other)
	}
	return err
}

func port(value string) (uint16, error) {
	n, err := strconv.ParseUint(value, 10, 16)
	if err != nil || n == 0 {
		return 0, errors.New("invalid port")
	}
	return uint16(n), nil
}

func run(args []string) error {
	usage := errors.New("use worker HOST PORT A|B, client|publish HOST PORT, replicas|reload PORT_A PORT_B, file ROOT SHA256, pressure ROOT or stream")
	if len(args) == 0 {
		return usage
	}
	mode := args[0]
	switch {
	case (mode == "worker" && len(args) == 4) || ((mode == "client" || mode == "publish") && len(args) == 3):
		host := args[1]
		if net.ParseIP(host).To4() == nil {
			return errors.New("expected IPv4 address")
		}
		p, err := port(args[2])
		if err != nil {
			return err
		}
		if mode == "worker" {
			if args[3] != "A" && args[3] != "B" {
				return usage
			}
			return worker(host, p, args[3])
		}
		return call(mode, host, p, 0)
	case (mode == "replicas" || mode == "reload") && len(args) == 3:
		a, err := port(args[1])
		if err != nil {
			return err
		}
		b, err := port(args[2])
		if err != nil {
			return err
		}
		return call(mode, loopback, a, b)
	case mode == "file" && len(args) == 3:
		return files(args[1], args[2])
	case mode == "pressure" && len(args) == 2:
		return pressure(args[1])
	case mode == "stream" && len(args) == 1:
		return stream()
	default:
		return usage
	}
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if os.Args[1] == "worker" {
		fmt.Println("STOPPED")
	} else {
		fmt.Println("PASS", os.Args[1])
	}
}
