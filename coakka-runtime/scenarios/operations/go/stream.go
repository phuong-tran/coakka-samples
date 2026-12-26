package main

import (
	"bytes"
	"errors"
	"fmt"
	rt "github.com/phuong-tran/coakka-runtime-go/v3"
	"sync"
	"time"
)

func waitSession(lane *rt.StreamLane, id string, direction rt.StreamDirection) (rt.StreamSessionSnapshot, error) {
	var state rt.StreamSessionSnapshot
	deadline := time.Now().Add(5 * time.Second)
	for !state.Terminal() {
		remaining := time.Until(deadline).Milliseconds()
		if remaining < 1 {
			return state, errors.New("stream timeout")
		}
		next, err := lane.WaitSession(id, direction, state.UpdateSequence, uint32(remaining))
		if err != nil {
			return state, err
		}
		state = next
	}
	return state, nil
}

func stream() (err error) {
	publisher, err := rt.OpenStreamLane(rt.DefaultStreamLaneConfig(), "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, publisher.Close()) }()
	subscriber, err := rt.OpenStreamLane(rt.DefaultStreamLaneConfig(), "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, subscriber.Close()) }()
	port, err := publisher.BoundPort()
	if err != nil {
		return err
	}
	token, err := newToken()
	if err != nil {
		return err
	}
	frames := [...]string{"frame-1", "frame-2", "frame-3"}
	index := 0
	source := func(destination []byte) rt.StreamSourceResult {
		if index == len(frames) {
			return rt.StreamSourceResult{Status: rt.StreamSourceEnd}
		}
		size := copy(destination, frames[index])
		index++
		return rt.StreamSourceResult{Status: rt.StreamSourceFrame, Size: size}
	}
	var mu sync.Mutex
	count := 0
	consume := func(frame []byte, _ rt.StreamFrameMetadata) rt.StreamConsumerDecision {
		// Compare borrowed bytes in this callback. Keep only the count.
		mu.Lock()
		defer mu.Unlock()
		if count >= len(frames) || !bytes.Equal(frame, []byte(frames[count])) {
			count = len(frames) + 1
			return rt.StreamConsumerStop
		}
		count++
		return rt.StreamConsumerContinue
	}
	spec := rt.StreamPublishSpec{SessionID: "orders", AuthorizationToken: token, FormatID: 1, MaxFrameBytes: 1024, Source: source}
	if err = publisher.PreparePublish(spec); err != nil {
		return err
	}
	if err = subscriber.Subscribe(rt.StreamSubscribeSpec{SessionID: "orders", AuthorizationToken: token, RemoteHost: loopback,
		RemotePort: port, FormatID: 1, MaxFrameBytes: 1024, InitialWindowBytes: 4096, TimeoutMillis: 3000, Consumer: consume}); err != nil {
		return err
	}
	sent, err := waitSession(publisher, "orders", rt.StreamPublish)
	if err != nil {
		return err
	}
	read, err := waitSession(subscriber, "orders", rt.StreamSubscribe)
	if err != nil {
		return err
	}
	mu.Lock()
	got := count
	mu.Unlock()
	if !sent.Succeeded() || !read.Succeeded() || got != len(frames) {
		return fmt.Errorf("unexpected stream: %v %v %d frames", sent.Result, read.Result, got)
	}
	if err = publisher.Forget("orders", rt.StreamPublish); err != nil {
		return err
	}
	if err = subscriber.Forget("orders", rt.StreamSubscribe); err != nil {
		return err
	}

	// Cancel a prepared session that has no subscriber.
	spec.SessionID = "idle"
	spec.AuthorizationToken, err = newToken()
	if err != nil {
		return err
	}
	if err = publisher.PreparePublish(spec); err != nil {
		return err
	}
	if err = publisher.Cancel("idle", rt.StreamPublish); err != nil {
		return err
	}
	canceled, err := waitSession(publisher, "idle", rt.StreamPublish)
	if err != nil {
		return err
	}
	if canceled.State != rt.StreamCanceled {
		return errors.New("expected canceled stream")
	}
	fmt.Println("Frames", got, "idle canceled")
	return publisher.Forget("idle", rt.StreamPublish)
}
