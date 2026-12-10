package main

import (
	"errors"
	"flag"
	"fmt"
	"os"
	"time"

	coakka "github.com/phuong-tran/coakka-runtime-go/v3"
)

const target = "ai.classify"

func run(port uint32, timeout time.Duration, prompt string) (err error) {
	host, err := coakka.StartRuntimeHost(coakka.ConnectorStartSpec{
		SystemName: "inference-demo",
		NodeID:     "go-client",
		Routes: []coakka.RouteSpec{{
			Target:   target,
			Strategy: coakka.RouteStrategySingleOwner,
			Endpoints: []coakka.EndpointSpec{{
				Host:   "127.0.0.1",
				Port:   port,
				Weight: 1,
			}},
		}},
		Network: coakka.OutboundOnlyNetwork(),
	}, "")
	if err != nil {
		return fmt.Errorf("start Go caller: %w", err)
	}
	defer func() {
		err = errors.Join(err, host.Close())
	}()

	reply, err := host.AskPayload(
		"go-client", target, []byte(prompt), timeout, coakka.DeliveryHintRouterDefault,
	)
	if err != nil {
		var terminal *coakka.DeadletterError
		if errors.As(err, &terminal) {
			return fmt.Errorf("request %s failed: deadletter %s: %w", target, terminal.Deadletter.Reason, err)
		}
		return fmt.Errorf("request %s failed: %w", target, err)
	}
	fmt.Println("Python classified:", string(reply))
	return nil
}

func main() {
	port := flag.Int("port", 19328, "Python worker loopback port")
	timeoutMillis := flag.Int("timeout-ms", 2000, "request wait budget in milliseconds")
	prompt := flag.String("text", "Where is my invoice?", "text to classify")
	flag.Parse()
	if *port < 1 || *port > 65535 || *timeoutMillis < 1 || *timeoutMillis > 60_000 || flag.NArg() != 0 {
		flag.Usage()
		os.Exit(2)
	}
	if err := run(uint32(*port), time.Duration(*timeoutMillis)*time.Millisecond, *prompt); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
