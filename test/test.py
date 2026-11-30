# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

"""Raw CCCCMMMM protocol with synchronous START and behavioral delay models."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer


def decode(word, medium_ps=2195, offset_ps=0):
    # Host-side calibration only; the hardware returns raw binary fields.
    return (word >> 4)*20000 - (word & 15)*medium_ps + offset_ps


async def status(dut, mask, value, limit=100):
    for _ in range(limit):
        if int(dut.uio_out.value)&mask == value:
            return
        await ClockCycles(dut.clk, 1)
        await Timer(1, unit="ns")
    assert False, f"Status timeout: {int(dut.uio_out.value):02x}"


async def launch(dut, mode=0):
    dut.ui_in.value=mode
    await ClockCycles(dut.clk,2)
    await FallingEdge(dut.clk)
    dut.ui_in.value=mode|1
    await RisingEdge(dut.clk)  # Interval origin is this sampled START edge.


async def measure(dut, interval_ns, extra_edges=False):
    await launch(dut)
    async def drive_stop():
        await Timer(interval_ns,unit="ns")
        dut.ui_in.value=3
        if extra_edges:
            await Timer(2,unit="ns");dut.ui_in.value=0
            await Timer(2,unit="ns");dut.ui_in.value=1
            await Timer(7,unit="ns");dut.ui_in.value=3
    stop_task=cocotb.start_soon(drive_stop())
    await status(dut,3,2,12)
    await stop_task
    await status(dut,3,1)
    flags=int(dut.uio_out.value)
    word=int(dut.uo_out.value)
    # Old byte-select/configuration pins are unused and cannot affect data.
    for pins in (4,8,16,32,60,128,0):
        dut.ui_in.value=pins
        await Timer(2,unit="ns")
        assert int(dut.uo_out.value)==word
    return word,flags


@cocotb.test()
async def test_project(dut):
    cocotb.start_soon(Clock(dut.clk,20,unit="ns").start())
    dut.ena.value=1;dut.ui_in.value=0;dut.uio_in.value=0;dut.rst_n.value=0
    await ClockCycles(dut.clk,12)
    dut.rst_n.value=1
    await ClockCycles(dut.clk,22)
    assert int(dut.uio_oe.value)==7
    dut.ui_in.value=2
    await ClockCycles(dut.clk,4)
    assert int(dut.uio_out.value)==0, "STOP before START began a measurement"
    dut.ui_in.value=0
    for periods in (0,1,2,6,12,14):
        for phase in (1,3.2,7.4,12,18):
            interval=periods*20+phase
            word,flags=await measure(dut,interval)
            assert not flags&4, (interval,flags)
            assert word>>4==periods+1, (interval,hex(word))
            assert abs(decode(word)-round(interval*1000))<=2500, (interval,hex(word),decode(word))
    # Capture must happen by reference edge 15 (300 ns), before count wraps.
    word,flags=await measure(dut,299)
    assert not flags&4 and word>>4==15
    for interval in (300,301,310,319,320,340,640,1280):
        previous=word
        word,flags=await measure(dut,interval)
        assert flags&4 and word==previous, (interval,flags,hex(word))
    first,_=await measure(dut,43.6)
    repeated,flags=await measure(dut,43.6,extra_edges=True)
    assert not flags&4 and repeated==first, "Additional edges overwrote STOP"
    # Hold START across completion: it must not automatically retrigger.
    await launch(dut)
    await Timer(43.6,unit="ns");dut.ui_in.value=3
    await status(dut,3,1)
    held=int(dut.uo_out.value)
    await ClockCycles(dut.clk,40)
    assert int(dut.uio_out.value)==1 and int(dut.uo_out.value)==held
    await launch(dut)
    await status(dut,3,2);await status(dut,3,1)
    assert int(dut.uio_out.value)&4, "Missing STOP did not time out"
    dut.ena.value=0
    await ClockCycles(dut.clk,2)
    assert int(dut.uio_oe.value)==0 and int(dut.uio_out.value)==0
    assert int(dut.uo_out.value)==0
    dut.ena.value=1;dut.ui_in.value=0
    await ClockCycles(dut.clk,22)
    await launch(dut)
    await status(dut,3,2)
    dut.rst_n.value=0;dut.ui_in.value=0
    await ClockCycles(dut.clk,3)
    dut.rst_n.value=1
    await ClockCycles(dut.clk,22)
    assert int(dut.uio_out.value)==0 and int(dut.uo_out.value)==0
    for delay in (.1,.4,.7,1.0,1.6,1.9):  # 1.6/1.9 ns cover codes 10/12
        dut.ui_in.value=64;dut.demo_delay_ns.value=delay
        await ClockCycles(dut.clk,22)
        await launch(dut,64)
        await status(dut,3,2,12)
        # Mode changes and external STOP cannot alter the active demo shot.
        dut.ui_in.value=3
        await status(dut,3,1)
        assert not int(dut.uio_out.value)&4
        word=int(dut.uo_out.value)
        assert word==int(delay/.152), (delay,word)
    dut.ui_in.value=64;dut.demo_delay_ns.value=2.0
    await ClockCycles(dut.clk,22)
    await launch(dut,64)
    await status(dut,3,2,12);await status(dut,3,1)
    assert int(dut.uio_out.value)&4 and int(dut.uo_out.value)==word
    dut.ui_in.value=64;dut.demo_enabled.value=0
    await ClockCycles(dut.clk,22)
    await launch(dut,64)
    await status(dut,3,2,12);await status(dut,3,1)
    assert int(dut.uio_out.value)&4
    dut.demo_enabled.value=1;dut.ui_in.value=0
    await ClockCycles(dut.clk,22)
    word,flags=await measure(dut,125.8)
    assert not flags&4 and abs(decode(word)-125800)<=2500


@cocotb.test()
async def test_start_sampling(dut):
    """Functional evidence of synchronous START; does not model metastability."""
    cocotb.start_soon(Clock(dut.clk,20,unit="ns").start())
    dut.ena.value=1;dut.ui_in.value=0;dut.uio_in.value=0;dut.rst_n.value=0
    dut.demo_enabled.value=1
    await ClockCycles(dut.clk,4)
    dut.rst_n.value=1
    await ClockCycles(dut.clk,24)
    # A pulse entirely between reference rising edges is lost.
    await FallingEdge(dut.clk)
    dut.ui_in.value=1
    await Timer(2,unit='ns');dut.ui_in.value=0
    await ClockCycles(dut.clk,5)
    await Timer(1,unit='ns')
    assert int(dut.uio_out.value)==0
    words=[]
    for after_falling in (1,4,8):
        dut.ui_in.value=0
        await ClockCycles(dut.clk,24)
        await FallingEdge(dut.clk)
        await Timer(after_falling,unit='ns');dut.ui_in.value=1
        await RisingEdge(dut.clk)
        # STOP measured from the sampled clock edge. Physical START edge moved.
        await Timer(47.4,unit='ns');dut.ui_in.value=3
        await status(dut,3,1)
        assert not int(dut.uio_out.value)&4
        words.append(int(dut.uo_out.value))
    assert len(set(words))==1,words
