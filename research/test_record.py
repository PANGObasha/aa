from record import new_events

seen, row = set(), lambda oid, status: {"order": {"oid": oid}, "status": status}
assert len(new_events([row(1, "open"), row(2, "open")], seen)) == 2
assert new_events([row(1, "open"), row(1, "canceled")], seen) == [row(1, "canceled")]
print("ok")
