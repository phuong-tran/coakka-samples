package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"fmt"
	rt "github.com/phuong-tran/coakka-runtime-go/v3"
	"os"
	"path/filepath"
	"time"
)

func newToken() (string, error) {
	var token [32]byte
	_, err := rand.Read(token[:])
	return hex.EncodeToString(token[:]), err
}

func waitFile(lane *rt.FileLane, id string, direction rt.FileTransferDirection) (rt.FileTransferSnapshot, error) {
	var state rt.FileTransferSnapshot
	deadline := time.Now().Add(5 * time.Second)
	for !state.Terminal() {
		remaining := time.Until(deadline).Milliseconds()
		if remaining < 1 {
			return state, errors.New("file timeout")
		}
		next, err := lane.WaitTransfer(id, direction, state.UpdateSequence, uint32(remaining))
		if err != nil {
			return state, err
		}
		state = next
	}
	return state, nil
}

func transfer(sender, receiver *rt.FileLane, root, name string, sha [32]byte, reject bool) error {
	source := filepath.Join(root, "input.bin")
	destination := filepath.Join(root, name)
	info, err := os.Stat(source)
	if err != nil {
		return err
	}
	size := uint64(info.Size())
	token, err := newToken()
	if err != nil {
		return err
	}
	port, err := receiver.BoundPort()
	if err != nil {
		return err
	}
	if err = receiver.PrepareReceive(rt.FileReceiveSpec{TransferID: name, AuthorizationToken: token,
		DestinationPath: destination, ExpectedSize: size, ExpectedSHA256: sha}); err != nil {
		return err
	}
	if err = sender.SubmitSend(rt.FileSendSpec{TransferID: name, AuthorizationToken: token, RemoteHost: loopback,
		RemotePort: port, SourcePath: source, ExpectedSize: size, ExpectedSHA256: sha, TimeoutMillis: 3000}); err != nil {
		return err
	}
	sent, err := waitFile(sender, name, rt.FileTransferSend)
	if err != nil {
		return err
	}
	// Source validation may refuse before the sender connects. Retire the reservation.
	if sent.Result == rt.FileResultSourceChanged {
		if err := receiver.Cancel(name, rt.FileTransferReceive); err != nil {
			return err
		}
	}
	received, err := waitFile(receiver, name, rt.FileTransferReceive)
	if err != nil {
		return err
	}
	fmt.Println("File terminals", sent.Result, received.Result)
	if reject {
		early := sent.Result == rt.FileResultSourceChanged && received.State == rt.FileTransferCanceled
		if _, err := os.Stat(destination); !errors.Is(err, os.ErrNotExist) || sent.Succeeded() || (!early && received.Result != rt.FileResultIntegrityMismatch) {
			return errors.New("expected integrity refusal without publication")
		}
	} else if !sent.Succeeded() || !received.Succeeded() || received.CommittedOffset != size {
		return errors.New("file did not complete")
	}
	return errors.Join(sender.Forget(name, rt.FileTransferSend), receiver.Forget(name, rt.FileTransferReceive))
}

func files(root, digest string) (err error) {
	value, err := hex.DecodeString(digest)
	if err != nil || len(value) != 32 {
		return errors.New("expected SHA-256 hex")
	}
	sender, err := rt.OpenFileLane(rt.DefaultFileLaneConfig(), "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, sender.Close()) }()
	receiver, err := rt.OpenFileLane(rt.DefaultFileLaneConfig(), "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, receiver.Close()) }()
	sha := [32]byte(value)
	if err = transfer(sender, receiver, root, "output.bin", sha, false); err != nil {
		return err
	}
	sha[0] ^= 1
	return transfer(sender, receiver, root, "rejected.bin", sha, true)
}

func pressure(root string) (err error) {
	config := rt.DefaultFileLaneConfig()
	config.QueueCapacity = 1
	lane, err := rt.OpenFileLane(config, "")
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, lane.Close()) }()
	reserve := func(id string) error {
		token, err := newToken()
		if err != nil {
			return err
		}
		return lane.PrepareReceive(rt.FileReceiveSpec{TransferID: id, AuthorizationToken: token, DestinationPath: filepath.Join(root, id), ExpectedSize: 1})
	}
	if err = reserve("first"); err != nil {
		return err
	}
	var status *rt.CoreStatusError
	if refusal := reserve("overflow"); !errors.As(refusal, &status) || status.Status != rt.COAKKAErrWouldBlock {
		return fmt.Errorf("expected capacity refusal, got %v", refusal)
	}
	fmt.Println("Capacity refusal", status.Status)
	for _, id := range []string{"first", "next"} {
		if id == "next" {
			if err = reserve(id); err != nil {
				return err
			}
		}
		if err = lane.Cancel(id, rt.FileTransferReceive); err != nil {
			return err
		}
		state, err := waitFile(lane, id, rt.FileTransferReceive)
		if err != nil {
			return err
		}
		if state.State != rt.FileTransferCanceled {
			return errors.New("expected canceled transfer")
		}
		if err = lane.Forget(id, rt.FileTransferReceive); err != nil {
			return err
		}
	}
	stats, err := lane.Stats()
	if err != nil {
		return err
	}
	fmt.Println("Retained", stats.RetainedRecords, "canceled", stats.CanceledTransfers)
	if stats.RetainedRecords != 0 || stats.PreparedReceives != 0 {
		return errors.New("outstanding transfers")
	}
	return nil
}
