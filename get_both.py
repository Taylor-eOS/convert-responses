import os
import sys
from dataclasses import dataclass
from typing import List
import pysbd
import settings

INPUT_FILE = settings.INPUT_FILE
OUTPUT_FILE = settings.OUTPUT_FILE

@dataclass
class Message:
    role: str
    content: str

def read_file(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def append_message(msgs: List[Message], role: str, lines: List[str]):
    body = '\n'.join(lines).strip()
    if role and body:
        msgs.append(Message(role=role, content=body))

def parse_messages(content: str) -> List[Message]:
    msgs: List[Message] = []
    roles = {'user': 'User', 'assistant': 'Assistant'}
    role = None
    buffer: List[str] = []
    previous_blank = True
    for line in content.splitlines():
        stripped = line.strip()
        header = stripped[:-1].strip().lower() if stripped.endswith(':') else None
        if previous_blank and header in roles:
            append_message(msgs, role, buffer)
            role = roles[header]
            buffer = []
        elif role is not None:
            buffer.append(line)
        previous_blank = not stripped
    append_message(msgs, role, buffer)
    return msgs

def summarize_assistant(text: str, char_threshold: int = 300, lang: str = 'en') -> str:
    if not text.strip():
        return ''
    seg = pysbd.Segmenter(language=lang, clean=False)
    try:
        sents = seg.segment(text)
    except Exception:
        sents = [text.strip()]
    sents = [s.strip() for s in sents if s.strip()]
    if not sents:
        return ''
    picked = [sents[0]]
    total = len(sents[0])
    for s in sents[1:]:
        if total >= char_threshold:
            break
        picked.append(s)
        total += len(s) + 1
    return ' '.join(picked)

def write_formatted(messages: List[Message], out_path: str):
    assistant_char_threshold = int(input("Assistant character threshold: "))
    with open(out_path, 'w', encoding='utf-8') as f:
        for idx, m in enumerate(messages):
            if m.role == 'Assistant':
                content = summarize_assistant(m.content, char_threshold=assistant_char_threshold)
            else:
                content = m.content.strip()
            f.write(f"{m.role}:\n")
            f.write(content + "\n")
            if idx != len(messages) - 1:
                f.write("\n")

def main():
    try:
        raw = read_file(INPUT_FILE)
    except FileNotFoundError:
        sys.exit(f"Input file not found: {INPUT_FILE}")
    messages = parse_messages(raw)
    if not messages:
        sys.exit("No messages parsed from input")
    write_formatted(messages, OUTPUT_FILE)
    print(f"Done. Wrote {len(messages)} messages to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
