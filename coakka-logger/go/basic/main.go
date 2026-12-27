package main

import (
	"fmt"
	"os"

	logger "github.com/phuong-tran/coakka-logger-go"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() (err error) {
	info, err := logger.ReadInfo("")
	if err != nil {
		return fmt.Errorf("read logger info: %w", err)
	}
	fmt.Printf("coakka_logger_info abi=%d version=%s git=%s\n", info.ABIVersion, info.RuntimeVersion, info.GitCommit)

	log, err := logger.Start(logger.LoggerSpec{
		SystemName: "go-sample-logger",
		MinLevel:   logger.LevelInfo,
	}, "")
	if err != nil {
		return fmt.Errorf("start logger: %w", err)
	}
	defer func() {
		if closeErr := log.Close(); closeErr != nil {
			if err != nil {
				err = fmt.Errorf("%w (close also failed: %v)", err, closeErr)
			} else {
				err = fmt.Errorf("close logger: %w", closeErr)
			}
		}
	}()

	const category = "samples.logger.go.basic"
	const message = `{"event":"hello","language":"go"}`
	sequence, accepted, err := log.Info(category, message)
	if err != nil {
		return fmt.Errorf("write INFO: %w", err)
	}
	if !accepted {
		return fmt.Errorf("expected INFO to be enabled")
	}

	record, err := log.AwaitNext(1000)
	if err != nil {
		return fmt.Errorf("read INFO: %w", err)
	}
	if record == nil {
		return fmt.Errorf("timed out waiting for record %d", sequence)
	}
	if record.Sequence != sequence || record.Level != logger.LevelInfo ||
		record.Category != category || record.Message != message {
		return fmt.Errorf("expected INFO sequence %d, got %+v", sequence, record)
	}

	fmt.Printf(
		"coakka_logger_record sequence=%d level=%s category=%s message=%s\n",
		record.Sequence,
		record.LevelName,
		record.Category,
		record.Message,
	)

	stats, err := log.Stats()
	if err != nil {
		return fmt.Errorf("read stats: %w", err)
	}
	if stats.QueueDepth != 0 || stats.EmittedCount != 1 || stats.DeliveredCount != 1 || stats.DroppedCount != 0 {
		return fmt.Errorf("unexpected stats after one write and one read: %+v", stats)
	}
	fmt.Printf(
		"coakka_logger_stats emitted=%d delivered=%d dropped=%d\n",
		stats.EmittedCount,
		stats.DeliveredCount,
		stats.DroppedCount,
	)
	return nil
}
