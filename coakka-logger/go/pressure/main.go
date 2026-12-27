package main

import (
	"errors"
	"fmt"
	"os"
	"strings"

	logger "github.com/phuong-tran/coakka-logger-go"
)

const (
	category        = "samples.logger.go.pressure"
	messageCapacity = 256
	queueCapacity   = 2
	attempts        = 8
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func checkOversizedRecord(log *logger.Logger) error {
	// With an empty queue, this refusal must come from the message size limit.
	_, accepted, err := log.Info(category, strings.Repeat("x", messageCapacity+1))
	var status *logger.StatusError
	if accepted || !errors.As(err, &status) || status.Status != logger.StatusRecordTooLarge {
		return fmt.Errorf("expected RECORD_TOO_LARGE, got accepted=%t error=%v", accepted, err)
	}
	stats, err := log.Stats()
	if err != nil {
		return fmt.Errorf("read stats after oversized record: %w", err)
	}
	if stats.QueueDepth != 0 || stats.EmittedCount != 0 || stats.DroppedCount != 0 {
		return fmt.Errorf("oversized record changed queue counters: %+v", stats)
	}
	return nil
}

func run() (err error) {
	log, err := logger.Start(logger.LoggerSpec{
		SystemName:      "go-pressure-logger",
		QueueCapacity:   queueCapacity,
		MessageCapacity: messageCapacity,
		MinLevel:        logger.LevelInfo,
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

	if _, accepted, err := log.Debug(category, "filtered"); err != nil || accepted {
		return fmt.Errorf("expected DEBUG to be filtered, got accepted=%t error=%v", accepted, err)
	}
	if err := checkOversizedRecord(log); err != nil {
		return err
	}

	// Keep both slots occupied until every write has returned.
	var pending [queueCapacity]struct {
		sequence uint64
		message  string
	}
	rejected := 0
	for index := 0; index < attempts; index++ {
		message := fmt.Sprintf(`{"event":"pressure","index":%d}`, index)
		sequence, accepted, err := log.Info(category, message)
		if index < queueCapacity {
			if err != nil {
				return fmt.Errorf("write INFO %d: %w", index, err)
			}
			if !accepted {
				return fmt.Errorf("INFO %d was filtered", index)
			}
			pending[index].sequence = sequence
			pending[index].message = message
			continue
		}

		var status *logger.StatusError
		if accepted || !errors.As(err, &status) || status.Status != logger.StatusQueueFull {
			return fmt.Errorf("INFO %d: expected QUEUE_FULL, got accepted=%t error=%v", index, accepted, err)
		}
		rejected++
	}

	beforeDrain, err := log.Stats()
	if err != nil {
		return fmt.Errorf("read stats before drain: %w", err)
	}
	if beforeDrain.QueueCapacity != queueCapacity || beforeDrain.QueueDepth != queueCapacity ||
		beforeDrain.QueueHighWatermark != queueCapacity || beforeDrain.DeliveredCount != 0 {
		return fmt.Errorf("expected a full queue before drain: %+v", beforeDrain)
	}

	for _, want := range pending {
		record, err := log.Poll()
		if err != nil {
			return fmt.Errorf("read record %d: %w", want.sequence, err)
		}
		if record == nil || record.Sequence != want.sequence || record.Level != logger.LevelInfo ||
			record.Category != category || record.Message != want.message {
			return fmt.Errorf("expected INFO sequence %d, got %+v", want.sequence, record)
		}
	}

	afterDrain, err := log.Stats()
	if err != nil {
		return fmt.Errorf("read stats after drain: %w", err)
	}
	if afterDrain.QueueDepth != 0 || afterDrain.EmittedCount != queueCapacity ||
		afterDrain.DeliveredCount != queueCapacity || afterDrain.DroppedCount != uint64(rejected) {
		return fmt.Errorf("unexpected stats after drain: %+v", afterDrain)
	}

	fmt.Printf(
		"coakka_logger_pressure attempts=%d accepted=%d rejected=%d capacity=%d highWatermark=%d\n",
		attempts,
		afterDrain.EmittedCount,
		rejected,
		beforeDrain.QueueCapacity,
		beforeDrain.QueueHighWatermark,
	)
	fmt.Printf(
		"coakka_logger_stats emitted=%d delivered=%d dropped=%d\n",
		afterDrain.EmittedCount,
		afterDrain.DeliveredCount,
		afterDrain.DroppedCount,
	)
	return nil
}
