# sample_project.py

import math
import json

# Global variable (bad practice)
resultData = {}

def processData(items, threshold):
    total = 0
    count = 0
    for i in range(len(items)):
        if items[i] > threshold:
            for j in range(5):  # nested loop increases complexity
                if j % 2 == 0:
                    total += items[i] * j
                else:
                    total -= items[i] / (j + 1)
                    if total > 1000:
                        print("Warning: Value too high")
                    else:
                        print("Value OK")
        else:
            print("Below threshold")
    return total, count


def calculateMetrics(data):
    sum_val = 0
    for val in data:
        if val > 0:
            sum_val += val
        else:
            sum_val -= val
    avg = sum_val / len(data)
    return avg


def compute_statistics(values):
    # Missing docstring intentionally
    metrics = {}
    avg = calculateMetrics(values)
    metrics["mean"] = avg
    metrics["max"] = max(values)
    metrics["min"] = min(values)
    metrics["variance"] = sum([(x - avg) ** 2 for x in values]) / len(values)
    return metrics


def print_report(values):
    stats = compute_statistics(values)
    print("Report:")
    print("Mean:", stats["mean"])
    print("Max:", stats["max"])
    print("Min:", stats["min"])
    print("Variance:", stats["variance"])
    # Long line (over 120 chars)
    print("This line is intentionally made very long to test the line length heuristic and ensure that the analyzer detects it properly, exceeding 120 characters limit.")


def generateData(size):
    # Generates dummy data list
    data = []
    for i in range(size):
        if i % 2 == 0:
            data.append(i * 1.5)
        else:
            data.append(-i)
    return data


def main():
    print("Starting data analysis...")
    items = generateData(30)
    total, count = processData(items, 10)
    print("Processing complete.")
    metrics = compute_statistics(items)
    print_report(items)
    print(f"Quality Metrics: total={total}, count={count}, mean={metrics['mean']:.2f}")


if __name__ == "__main__":
    main()
