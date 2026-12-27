using CoAkka.Logger;

const string category = "samples.logger.csharp.pressure";
var spec = new LoggerStartSpec(
    "csharp-logger-pressure", QueueCapacity: 2, MessageCapacity: 256, MinLevel: LoggerLevel.Info);

// This release reports a below-level write as successful with sequence zero.
// Measure it on its own so its drop cannot be counted as a full queue.
using (var filter = LoggerHost.Start(spec))
{
    var ok = filter.TryLog(LoggerLevel.Debug, category, "filtered", out var sequence);
    var filtered = filter.Stats();
    if (!ok || sequence != 0 || filtered.QueueDepth != 0 || filtered.EmittedCount != 0 ||
        filtered.DeliveredCount != 0 || filtered.DroppedCount != 1)
    {
        throw new InvalidOperationException("unexpected DEBUG filter result");
    }
}

using var logger = LoggerHost.Start(spec);
// A bad record has its own error. Counting it as queue pressure would hide the cause.
try
{
    logger.TryInfo(category, new string('x', 257), out _);
    throw new InvalidOperationException("expected RecordTooLarge");
}
catch (LoggerException error) when (error.Status == LoggerStatus.RecordTooLarge)
{
    Console.WriteLine("coakka_logger_oversized status=RecordTooLarge");
}

var initial = logger.Stats();
if (initial.QueueDepth != 0 || initial.EmittedCount != 0 || initial.DroppedCount != 0)
{
    throw new InvalidOperationException("unexpected counters before pressure");
}

const int attempts = 8;
var pending = new List<(ulong Sequence, string Message)>();
var rejected = 0;
for (var i = 0; i < attempts; i++)
{
    var message = $"{{\"event\":\"pressure\",\"index\":{i}}}";
    if (logger.TryInfo(category, message, out var sequence))
    {
        pending.Add((sequence, message));
    }
    else
    {
        rejected++;
    }
}

var full = logger.Stats();
if (full.QueueDepth != 2 || full.QueueHighWatermark != 2)
{
    throw new InvalidOperationException("expected a full queue");
}

var accepted = pending.Count;
foreach (var expected in pending)
{
    var record = logger.AwaitNext(1000) ?? throw new InvalidOperationException("missing accepted record");
    if (record.Sequence != expected.Sequence || record.Category != category || record.Message != expected.Message)
    {
        throw new InvalidOperationException("unexpected record or read order");
    }
}

var stats = logger.Stats();
if (stats.QueueDepth != 0 || accepted != 2 || rejected != 6 || stats.EmittedCount != 2 || stats.DeliveredCount != 2 || stats.DroppedCount != 6)
{
    throw new InvalidOperationException($"unexpected pressure result accepted={accepted} rejected={rejected} dropped={stats.DroppedCount}");
}

Console.WriteLine($"coakka_logger_pressure attempts={attempts} accepted={accepted} rejected={rejected} capacity={stats.QueueCapacity} highWatermark={stats.QueueHighWatermark} language=csharp");
Console.WriteLine($"coakka_logger_stats emitted={stats.EmittedCount} delivered={stats.DeliveredCount} dropped={stats.DroppedCount} language=csharp");
