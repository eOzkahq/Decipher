const ANSI_PATTERN = /\x1b\[[0-9;]*[a-zA-Z]/g;

/**
 * Strip ANSI escape sequences and normalize line endings and outer whitespace.
 */
export function normalize(input: string): string {
  return input
    .replace(ANSI_PATTERN, "")
    .replace(/\r\n/g, "\n")
    .replace(/\r/g, "\n")
    .trim();
}
