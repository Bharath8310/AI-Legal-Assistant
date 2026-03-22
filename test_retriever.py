from rag.retriever import LegalRetriever

r = LegalRetriever()

res = r.search("right to education", k=3)

for c in res:
    print(c["source"], c["section"])