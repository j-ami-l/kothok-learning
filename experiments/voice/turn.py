"""Sound, turns and waiting, with made-up sound. Only Python is needed. The README shows how to start it.

python3 voice/turn.py               all measurements, about 2 seconds
python3 voice/turn.py sound.wav     also save the sound, so that you can listen to it
"""

import array
import asyncio
import math
import random
import sys
import time
import wave

RATE, FRAME_MS = 16_000, 20
FRAME = RATE * FRAME_MS // 1000  # numbers in one frame
random.seed(7)


# ---- 1. sound is a list of numbers ----
def talk(ms: int, loud: float = 0.3) -> list[float]:
    """A humming tone that gets louder and softer, about like syllables."""
    return [loud * (0.6 + 0.4 * math.sin(2 * math.pi * 4 * i / RATE)) * math.sin(2 * math.pi * 160 * i / RATE)
            for i in range(RATE * ms // 1000)]


def quiet(ms: int) -> list[float]:
    return [0.0] * (RATE * ms // 1000)


def add_noise(sound: list[float], loud: float) -> list[float]:
    return [x + random.gauss(0, loud) for x in sound]


def to_bytes(sound: list[float]) -> bytes:
    return array.array("h", (int(max(-1, min(1, x)) * 32767) for x in sound)).tobytes()


# ---- 2. VAD: is somebody speaking? ----
def loudness(sound: list[float]) -> list[float]:
    """One number per frame: the root of the mean square."""
    return [math.sqrt(sum(x * x for x in sound[i:i + FRAME]) / FRAME) for i in range(0, len(sound) - FRAME + 1, FRAME)]


def is_speech(frames: list[float], limit: float, min_ms: int = 0) -> list[bool]:
    """Louder than the limit, for at least min_ms without a break."""
    out, run = [], 0
    for value in frames:
        run = run + 1 if value > limit else 0
        out.append(run > 0 and run * FRAME_MS >= min_ms)
    return out


def turns(speech: list[bool], silence_ms: int) -> list[int]:
    """Every moment (ms) when the program thinks: the person has finished."""
    ends, spoke, still = [], False, 0
    for number, on in enumerate(speech, start=1):
        if on:
            spoke, still = True, 0
        elif spoke:
            still += FRAME_MS
            if still >= silence_ms:
                ends.append(number * FRAME_MS)
                spoke, still = False, 0
    return ends


# ---- 3. waiting for each other, or overlapping (times are invented, from Kothok's budget) ----
WORDS = "Delivery inside Dhaka costs 60 taka. It takes one or two days. Outside Dhaka it costs 120 taka.".split()


async def write_words():
    await asyncio.sleep(0.4)  # the first word of the model
    for word in WORDS:
        yield word
        await asyncio.sleep(0.04)


async def speak(sentence: str) -> None:
    await asyncio.sleep(0.2)  # the first sound of TTS


async def first_sound(overlap: bool) -> float:
    start, sentence = time.perf_counter(), []
    async for word in write_words():
        sentence.append(word)
        if overlap and word.endswith("."):
            break
    await speak(" ".join(sentence))
    return (time.perf_counter() - start) * 1000


# ---- 4. packets that come too late (an invented network) ----
def late(buffer_ms: int, delays: list[float]) -> float:
    return 100 * sum(d > buffer_ms for d in delays) / len(delays)


def main() -> None:
    # speaks 1.2 s, thinks for 0.24 s, speaks 0.8 s, then is silent
    clean = quiet(300) + talk(1200) + quiet(240) + talk(800) + quiet(1200)
    sound = add_noise(clean, 0.01)
    if len(sys.argv) > 1:
        with wave.open(sys.argv[1], "wb") as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(RATE)
            f.writeframes(to_bytes(sound))
        print(f"saved {sys.argv[1]}")

    data, seconds = to_bytes(sound), len(sound) / RATE
    print(f"\n1. Sound\n  {seconds:.2f} s = {len(sound):,} numbers = {len(data) / 1000:.0f} KB, that is {len(data) / 1000 / seconds:.0f} KB per second")
    print(f"  one frame of {FRAME_MS} ms = {FRAME} numbers = {FRAME * 2} bytes")

    frames = loudness(sound)
    print("\n2. Loudness, one sign for 40 ms\n  " + "".join("▁▂▃▄▅▆▇█"[min(7, int(max(pair) * 30))] for pair in zip(frames[::2], frames[1::2])))
    print("  the person really stops at 2540 ms")
    for silence in (150, 300, 800):
        found = turns(is_speech(frames, 0.05), silence)
        print(f"  wait for {silence} ms of silence: finished at {', '.join(map(str, found))} ms{'   ◄ cut in!' if len(found) > 1 else ''}")

    tv = loudness(add_noise(clean, 0.08))
    floor = sorted(tv)[len(tv) // 10]
    print("\n3. A loud room (a TV is on)")
    for name, limit in (("fixed limit 0.05", 0.05), (f"limit from the room, 1.5 x {floor:.2f}", 1.5 * floor)):
        found = turns(is_speech(tv, limit), 300)
        print(f"  {name}: {'finished at ' + ', '.join(map(str, found)) + ' ms' if found else 'never finished'}{'   ◄ cut in!' if len(found) > 1 else ''}")

    door = loudness(add_noise(quiet(400) + talk(60, 0.9) + quiet(400), 0.01))
    print("\n4. A door closes (60 ms, very loud) while the agent is speaking")
    for least in (0, 200):
        print(f"  speech must last {least} ms: {'agent stops talking' if any(is_speech(door, 0.05, least)) else 'agent goes on'}")

    async def race() -> list[float]:
        return list(await asyncio.gather(first_sound(False), first_sound(True)))

    whole, first = asyncio.run(race())
    print(f"\n5. First sound after the question is known (model and TTS are played)\n  wait for the whole answer: {whole:.0f} ms\n  start with the first sentence: {first:.0f} ms")

    delays = [random.expovariate(1 / 15) for _ in range(20_000)]
    print("\n6. Packets that come too late, with an average delay of 15 ms")
    for size in (0, 20, 40, 60, 100):
        print(f"  buffer {size:3} ms: {late(size, delays):5.1f} % lost")


if __name__ == "__main__":
    main()
