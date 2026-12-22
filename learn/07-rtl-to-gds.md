# Lesson 7: From Verilog to a layout

The factory does not accept Verilog. It needs the exact shape of every piece of every layer. A chain of programs makes the translation. This project uses **LibreLane**, which runs open-source tools in order.

| Step | What happens | Tool |
|---|---|---|
| Synthesis | Verilog becomes a list of standard cells and connections | Yosys |
| Floorplan | The outline is fixed, and power lines and pins are drawn | OpenROAD |
| Placement | Every cell gets a position, with connected cells kept close | OpenROAD |
| Clock tree | Buffers spread the clock so it arrives everywhere at nearly the same moment | OpenROAD |
| Routing | Wires are drawn on several metal layers | OpenROAD |
| Sign-off | Final checks | Magic, KLayout, Netgen, OpenSTA |

The result is a **GDS** file: a long list of polygons, each on a numbered layer.

## The final checks

- **DRC** (design rule check): are any shapes too thin or too close to manufacture?
- **LVS** (layout versus schematic): work out the circuit from the drawn shapes and compare it with the intended one.
- **Antenna check:** during manufacture, long wires can collect charge and damage a transistor.
- **Timing:** can signals get where they need to be before the next clock tick?

In this repository GitHub runs the whole chain on every change, then runs the functional tests again on the finished gates. See the `gds` workflow in the Actions tab.

Next: [Timing, area and power](08-timing-area-power.md)
