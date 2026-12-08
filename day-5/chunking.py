
import re


def split_into_pieces(text):
    pieces = []

    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(paragraph) <= 500:
            pieces.append(paragraph)
            continue

        sentences = re.split(r"(?<=[.!?])\s+", paragraph)

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            if len(sentence) <= 500:
                pieces.append(sentence)
            else:
                for i in range(0, len(sentence), 450):
                    pieces.append(sentence[i:i + 450])

    return pieces


def recursive_chunk_text(text, chunk_size=500, overlap=50):
    pieces = split_into_pieces(text)

    chunks = []
    current = ""

    for piece in pieces:
        candidate = f"{current}\n\n{piece}" if current else piece

        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)

            if len(piece) > chunk_size:
                current = piece[:chunk_size]
            else:
                current = piece

    if current:
        chunks.append(current)

    # Add overlap between consecutive chunks.
    overlapped_chunks = []

    for index, chunk in enumerate(chunks):
        if index == 0:
            overlapped_chunks.append(chunk)
        else:
            previous_tail = chunks[index - 1][-overlap:]
            overlapped_chunks.append(previous_tail + "\n" + chunk)

    return overlapped_chunks


def create_parent_child_chunks(documents):
    parent_chunks = []
    child_chunks = []

    for doc_index, document in enumerate(documents):
        source = document["source"]

        sections = re.split(r"(?=^#{1,2}\s)", document["content"], flags=re.MULTILINE)

        for section_index, section in enumerate(sections):
            section = section.strip()

            if not section:
                continue

            parent_id = f"parent_{doc_index}_{section_index}"

            parent = {
                "parent_id": parent_id,
                "source": source,
                "content": section
            }

            parent_chunks.append(parent)

            children = recursive_chunk_text(section)

            for child_index, child in enumerate(children):
                child_chunks.append({
                    "child_id": f"{parent_id}_{child_index}",
                    "parent_id": parent_id,
                    "source": source,
                    "content": child
                })

    return parent_chunks, child_chunks


if __name__ == "__main__":
    from ingest import load_documents

    documents = load_documents()
    parents, children = create_parent_child_chunks(documents)

    print("Parent sections:", len(parents))
    print("Child chunks:", len(children))

    for child in children[:5]:
        print("\nChild ID:", child["child_id"])
        print("Parent ID:", child["parent_id"])
        print("Content:", child["content"][:150])
