import os
import html
from dataclasses import dataclass
from typing import List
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
            content = file.read()
        return content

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

class HTMLGenerator:
    def __init__(self, messages: List[Message], output_filepath: str):
        self.messages = messages
        self.output_filepath = output_filepath

    def generate_html(self):
        html_content = self.build_html()
        with open(self.output_filepath, 'w', encoding='utf-8') as file:
            file.write(html_content)
        print(f"HTML file has been generated at {self.output_filepath}")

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
            display: flex;
        }}
        .message.user .avatar {{
            background-color: #007bff;
            color: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 10px;
            font-weight: bold;
        }}
        .message.assistant .avatar {{
            background-color: #28a745;
            color: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 10px;
            font-weight: bold;
        }}
        .message .content {{
            background-color: #f1f1f1;
            padding: 10px 15px;
            border-radius: 8px;
            position: relative;
            max-width: 100%;
        }}
        .message.user .content {{
            background-color: #A9A9A9;
        }}
        .message.assistant .content {{
            background-color: #f1f1f1;
        }}
        .message.user {{
            flex-direction: row;
        }}
        .message.assistant {{
            flex-direction: row-reverse;
        }}
        .message.assistant .content {{
            text-align: left;
        }}
        .message.user .content {{
            text-align: left;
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
            avatar_letter = 'U' if msg.role == 'User' else 'A'
            message_block = f"""
        <div class="message {role}">
            <div class="content">
                <strong>{msg.role}:</strong><br>
                {msg.content}
            </div>
        </div>"""
            message_html += message_block
        return message_html

def main():
    input_filepath = settings.INPUT_FILE
    output_filepath = os.path.splitext(input_filepath)[0] + '.html'
    parser = ConversationParser(input_filepath)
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
    generator = HTMLGenerator(messages, output_filepath)
    generator.generate_html()

if __name__ == "__main__":
    main()
