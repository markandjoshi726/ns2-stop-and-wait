# Stop-and-wait behavior in NS2

**Markand Joshi and Prit Barot** · Computer Networks, Nirma University

What happens when TCP can send only one packet at a time? In this two-node simulation, each new transmission starts at the exact instant the preceding acknowledgment reaches the sender. The trace shows one initial SYN and six data segments.

![Time runs left to right. Seven TCP packets travel to the receiver and seven acknowledgments return, with no overlapping exchanges.](example/timing.svg)

[Simulation script](stop-and-wait.tcl) · [Event trace](example/stop.tr) · [NAM replay](example/stop.nam) · [Trace checker](check.py)

## Reproduce the result

Check the bundled example with Python 3.8 or later. No third-party Python packages are needed.

```sh
python3 check.py example/stop.tr
```

With NS2 installed, run the model and regenerate the diagram from a fresh trace.

```sh
ns stop-and-wait.tcl
python3 check.py output/stop.tr --svg output/timing.svg
```

For an optional graphical replay, run `nam example/stop.nam` on a desktop with Network Animator installed. The simulation runs without a display.

## Reading the trace

The model uses FTP over TCP with both the window and maximum congestion window capped at one packet. The duplex link uses DropTail, a forward queue limit of 10 packets, a rate of 200 kbit/s and a one-way propagation delay of 200 ms. No loss model is enabled.

| Exchange | Sent (s) | Received (s) | ACK returned (s) | Round trip |
| --- | ---: | ---: | ---: | ---: |
| SYN, sequence 0 | 0.1000 | 0.3016 | 0.5032 | 403.2 ms |
| First data, sequence 1 | 0.5032 | 0.7448 | 0.9464 | 443.2 ms |
| Last data, sequence 6 | 2.7192 | 2.9608 | 3.1624 | 443.2 ms |

The 1,040-byte data packet takes 41.6 ms to serialize. The 40-byte ACK takes 1.6 ms. Adding 400 ms for propagation in both directions gives **443.2 ms** per data exchange. The final ACK was already in flight at the 3.0 s application cutoff. Its arrival is a link trace event after agent detachment. The simulator closes the files at 3.5 s.

## Reconstruction notes

This reconstruction follows the Tcl listing and Figure 8 of our assignment, *Study of Network Simulator NS2*. The example files were generated with NS2 2.35. The script makes the bit rate explicit, writes both trace formats and leaves NAM playback optional. The diagram uses actual trace events because the manually scheduled captions in the listing differ from the packet timestamps.

The checker compares all seven TCP and ACK arrival pairs with Figure 8 and checks queue events, sequence numbers, directions and packet sizes for this specific lossless run. The model illustrates stop-and-wait behavior through TCP window limits. It does not implement a separate ARQ protocol or test recovery from packet loss.

The assignment cites [Dr. Gururaj H L’s Tcl introduction](https://youtu.be/5uUYxuGf9Io) and [Manikant Savadatti’s NS2 walkthrough](https://www.youtube.com/watch?v=xukl8RHB87s).
