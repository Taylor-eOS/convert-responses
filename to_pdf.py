import os
import html
from dataclasses import dataclass
from typing import List
from weasyprint import HTML
import settings

@dataclass
class Message:
    role: str
    content: str

class ConversationParser:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.messages: List[Message] = []

    def read_file(self) -> str:
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"The file {self.filepath} does not exist.")
        with open(self.filepath, 'r', encoding='utf-8') as file:
            return file.read()

    def add_message(self, role: str, lines: List[str]):
        text = '\n'.join(lines).strip()
        if role and text:
            self.messages.append(Message(role=role, content=html.escape(text).replace('\n', '<br>')))

    def parse_content(self, content: str):
        role = None
        buffer = []
        previous_blank = True
        for line in content.splitlines():
            stripped = line.strip()
            header = stripped[:-1].strip() if stripped.endswith(':') else None
            if previous_blank and header in ('User', 'Assistant'):
                self.add_message(role, buffer)
                role = header
                buffer = []
            elif role is not None:
                buffer.append(line)
            previous_blank = not stripped
        self.add_message(role, buffer)

    def get_messages(self) -> List[Message]:
        return self.messages

class PDFGenerator:
    def __init__(self, messages: List[Message], output_filepath: str):
        self.messages = messages
        self.output_filepath = output_filepath

    def generate_pdf(self):
        html_content = self.build_html()
        HTML(string=html_content).write_pdf(self.output_filepath)
        print(f"PDF file has been generated at {self.output_filepath}")

    def build_html(self) -> str:
        html_structure = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Conversation</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background-color: #f5f5f5;
            padding: 20px;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background-color: #ffffff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }}
        .message {{
            margin-bottom: 20px;
        }}
        .message.user .content {{
            background-color: #D3D3D3;
            padding: 10px 15px;
            border-radius: 8px;
            text-align: left;
        }}
        .message.assistant .content {{
            background-color: #A9A9A9;
            padding: 10px 15px;
            border-radius: 8px;
            text-align: left;
        }}
        .role {{
            font-weight: bold;
            margin-bottom: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        {self.build_messages()}
    </div>
</body>
</html>
"""
        return html_structure

    def build_messages(self) -> str:
        message_html = ""
        for msg in self.messages:
            role = msg.role.lower()
            message_block = f"""
        <div class="message {role}">
            <div class="role">{msg.role}:</div>
            <div class="content">
                {msg.content}
            </div>
        </div>
"""
            message_html += message_block
        return message_html

def main():
    input_file = settings.INPUT_FILE
    output_file = os.path.splitext(input_file)[0] + '.pdf'
    parser = ConversationParser(input_file)
    try:
        content = parser.read_file()
    except FileNotFoundError as e:
        print(e)
        return
    parser.parse_content(content)
    messages = parser.get_messages()
    if not messages:
        print("No valid messages found in the conversation file.")
        return
    generator = PDFGenerator(messages, output_file)
    generator.generate_pdf()

if __name__ == "__main__":
    main()
