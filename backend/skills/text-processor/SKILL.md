---
name: text-processor
description: Provides text transformation operations including lowercase, uppercase, and string reversal. Use when working with text manipulation tasks.
operations:
  - id: lowercase
    name: Convert to Lowercase
    description: Transform text to lowercase
    handler: handler_lowercase.py
    input_schema:
      type: object
      properties:
        text:
          type: string
          description: The text to convert
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
          description: The converted text
    examples:
      - input: {text: "HELLO WORLD"}
        output: {result: "hello world"}

  - id: uppercase
    name: Convert to Uppercase
    description: Transform text to uppercase
    handler: handler_uppercase.py
    input_schema:
      type: object
      properties:
        text:
          type: string
          description: The text to convert
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
    examples:
      - input: {text: "hello world"}
        output: {result: "HELLO WORLD"}

  - id: reverse
    name: Reverse Text
    description: Reverse the characters in text
    handler: handler_reverse.py
    input_schema:
      type: object
      properties:
        text:
          type: string
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
    examples:
      - input: {text: "hello"}
        output: {result: "olleh"}
---

# Text Processor

Text transformation utility providing multiple operations for string manipulation.

## Quick Start

Use the text processor to transform strings:

- **Lowercase**: Convert any text to lowercase
- **Uppercase**: Convert any text to uppercase
- **Reverse**: Reverse the character order

## Best Practices

1. **Large Texts**: For very large texts, consider breaking into chunks
2. **Performance**: Operations are optimized for strings up to 1MB
3. **Unicode**: Full Unicode support including emojis and special characters

## Examples

### Lowercase Operation
Input: "Hello World"
Output: "hello world"

### Working with Different Languages
Input: "CAFÉ FRANÇAIS"
Output: "café français"

## API Reference

### Lowercase Operation
Converts any input text to lowercase characters.

- **Input**: `text` (string)
- **Output**: `result` (string)
- **Timeout**: 5 seconds

### Uppercase Operation
Converts any input text to uppercase characters.

- **Input**: `text` (string)
- **Output**: `result` (string)
- **Timeout**: 5 seconds

### Reverse Operation
Reverses the order of characters in the input text.

- **Input**: `text` (string)
- **Output**: `result` (string)
- **Timeout**: 5 seconds
