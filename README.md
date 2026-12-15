# thonny-streamlit-runner

Run and stop [Streamlit](https://streamlit.io) apps from the [Thonny](https://thonny.org) IDE.

## Features

- **Run → Run current script with Streamlit** (`Ctrl+F5`, also on the toolbar)
- **Run → Stop Streamlit**
- A **Streamlit** view showing the server's output, with errors highlighted in red
- Uses the interpreter selected in Thonny, so Streamlit must be installed there
- Server is stopped when Thonny closes

Debugging support is planned.

## Installation

Install via **Tools → Manage packages…** (`thonny-streamlit-runner`), or `pip install thonny-streamlit-runner`, then restart Thonny. Also install `streamlit` into Thonny's interpreter.

## Development

```bash
uv run --group test pytest -v
```

## Licence

MIT
