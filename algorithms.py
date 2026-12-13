# algorithms.py
"""Page Replacement Algorithm Simulator: FIFO, LRU, and Optimal."""

def simulate(reference_string, frame_count, algorithm):
    if not isinstance(frame_count, int) or frame_count <= 0:
        raise ValueError("Frame count must be a positive integer.")
    if not reference_string:
        raise ValueError("Reference string cannot be empty.")
    if any(not isinstance(page, int) or page < 0 for page in reference_string):
        raise ValueError("Page numbers must be non-negative integers.")

    algorithm = algorithm.upper()
    if algorithm not in ("FIFO", "LRU", "OPTIMAL"):
        raise ValueError("Algorithm must be FIFO, LRU, or OPTIMAL.")

    frames = [None] * frame_count
    hits = faults = fifo_pointer = 0
    last_used = {}
    steps = []

    for i, page in enumerate(reference_string):
        replaced = None
        if page in frames:
            status = "HIT"
            hits += 1
        else:
            status = "FAULT"
            faults += 1
            if None in frames:
                index = frames.index(None)
            elif algorithm == "FIFO":
                index = fifo_pointer
                fifo_pointer = (fifo_pointer + 1) % frame_count
            elif algorithm == "LRU":
                index = min(range(frame_count),
                            key=lambda x: last_used[frames[x]])
            else:
                future_pages = reference_string[i + 1:]
                next_uses = []
                for frame_index, current_page in enumerate(frames):
                    if current_page not in future_pages:
                        next_uses.append((float("inf"), frame_index))
                    else:
                        next_uses.append(
                            (future_pages.index(current_page), frame_index))
                index = max(next_uses)[1]

            replaced = frames[index]
            frames[index] = page

        last_used[page] = i
        steps.append({
            "step": i + 1,
            "page": page,
            "frames": frames.copy(),
            "status": status,
            "replaced": replaced
        })

    return {
        "algorithm": algorithm,
        "steps": steps,
        "hits": hits,
        "faults": faults,
        "fault_ratio": faults / len(reference_string),
        "total_pages": len(reference_string)
    }


def fifo(reference_string, frame_count):
    result = simulate(reference_string, frame_count, "FIFO")
    return result


def lru(reference_string, frame_count):
    return simulate(reference_string, frame_count, "LRU")


def optimal(reference_string, frame_count):
    return simulate(reference_string, frame_count, "OPTIMAL")


if __name__ == "__main__":

    pages = [7, 0, 1, 2, 0, 3, 0, 4]
    frame_count = 3

    algorithms = [
        ("FIFO", fifo),
        ("LRU", lru),
        ("OPTIMAL", optimal)
    ]

    for name, algorithm in algorithms:

        result = algorithm(pages, frame_count)

        print(f"\n{name} Page Replacement")
        print("-" * 50)

        print("Step\tPage\tFrames\t\tStatus\tReplaced")

        for step in result["steps"]:
            print(
                step["step"],
                step["page"],
                step["frames"],
                step["status"],
                step["replaced"],
                sep="\t"
            )

        print("\nTotal Hits:", result["hits"])
        print("Total Faults:", result["faults"])

        print(
            f"Page Fault Ratio: {result['fault_ratio']:.2%}"
        )
