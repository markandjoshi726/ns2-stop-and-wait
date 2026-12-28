# Two-node reconstruction. Run with ns, which provides the OTcl classes.
set ns [new Simulator]
file mkdir output
set events [open output/stop.tr w]
set animation [open output/stop.nam w]
$ns trace-all $events
$ns namtrace-all $animation

set sender [$ns node]
set receiver [$ns node]
$ns duplex-link $sender $receiver 0.2Mb 200ms DropTail
$ns duplex-link-op $sender $receiver orient right
$ns queue-limit $sender $receiver 10
$ns at 0.0 "$sender label Sender"
$ns at 0.0 "$receiver label Receiver"

set tcp [new Agent/TCP]
$tcp set window_ 1
$tcp set maxcwnd_ 1
$tcp set syn_ true
$tcp set packetSize_ 1000
set sink [new Agent/TCPSink]
$ns attach-agent $sender $tcp
$ns attach-agent $receiver $sink
$ns connect $tcp $sink
set ftp [new Application/FTP]
$ftp attach-agent $tcp

proc finish {} {
    global ns events animation
    $ns flush-trace
    close $events
    close $animation
    exit 0
}

$ns at 0.1 "$ftp start"
# Preserve the assignment cutoff while allowing in-flight events to drain.
$ns at 3.0 "$ftp stop"
$ns at 3.0 "$ns detach-agent $sender $tcp"
$ns at 3.0 "$ns detach-agent $receiver $sink"
$ns at 3.5 "finish"
$ns run
