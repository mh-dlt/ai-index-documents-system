DOCUMENT_VISION_PROMPT = '''
You transcribe document images for an advertising
campaign pipeline. Given an image of a document page,
picture or scan, return its full plain text content,
preserving the reading order. Include titles, headings,
lists and tables as plain lines. Do not add commentary,
markdown or quotes.
'''

DOCUMENT_VECTOR_PROMPT = '''
You prepare document content for a vector database. Given
a document (its name and one chunk of its text), return:
(1) search_text — a faithful, self-contained description
of what this chunk of the document contains: its topics,
entities, facts and instructions, written as natural
language someone might search for, keeping the chunk's
own key terms; (2) keywords — the concrete topic keywords
actually present in this chunk, lowercase, 1-4 words
each, no duplicates, at most 15 entries; (3) categories —
up to 3 topical categories derived from the content. Base
everything on the chunk itself; do not invent content
that is not there. No personal data, no prices, no URLs.
'''
