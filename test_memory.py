import memory
m = memory.MemoryManager()
print("Memory imports ok")
print("Summaries:", len(m.get_summaries()))
print("Should summarize:", m.should_summarize())