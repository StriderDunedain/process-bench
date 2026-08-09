from procbench import (
    DirectlyFollowsMiner,
    directly_follows_to_dot,
    load_csv_event_log,
)

log = load_csv_event_log("data/example_log.csv")

print(f"Cases: {len(log)}")
print(f"Events: {sum(len(trace) for trace in log)}")

miner = DirectlyFollowsMiner()
model = miner.discover(log)

print("\nActivities:")
print(model.activities)

print("\nStart counts:")
print(dict(model.start_counts))

print("\nEnd counts:")
print(dict(model.end_counts))

print("\nEdges:")
for edge, count in model.edge_counts.items():
    print(f"{edge[0]} -> {edge[1]}: {count}")

dot = directly_follows_to_dot(model)

with open("process.dot", "w", encoding="utf-8") as f:
    f.write(dot)

print("\nWrote process.dot")
