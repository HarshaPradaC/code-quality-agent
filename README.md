# Code Quality Agent

A comprehensive code quality analysis tool that provides automated code quality scoring, linting, complexity analysis, and AI-powered suggestions for Python and JavaScript projects.

## Features

- **Multi-Language Support**: Analyzes Python and JavaScript/Node.js code
- **Comprehensive Metrics**:
  - Lint error and warning detection
  - Cyclomatic complexity analysis
  - Maintainability index calculation
  - Code readability heuristics
- **AI-Powered Suggestions**: Generates actionable improvement tips using Google Gemini AI
- **Quality Scoring**: Provides an overall quality score (0-100) with detailed breakdown
- **VS Code Extension**: Includes a client extension for seamless IDE integration
- **JSON Reporting**: Generates detailed analysis reports in JSON format

## Project Structure

```
code-quality-agent/
├── core/                       # Core analysis engine
│   ├── analyze.py             # Main analysis orchestrator
│   ├── ai_suggestions.py      # AI-powered suggestion generator
│   ├── py_heuristics.py       # Python readability heuristics
│   ├── score_utils.py         # Quality score computation
│   └── cqrc.defaults.json     # Default configuration
├── client/                     # VS Code extension
│   └── vscode-extension/
│       ├── src/
│       │   └── extension.ts   # Extension entry point
│       ├── package.json
│       └── tsconfig.json
├── samples/                    # Sample files for testing
├── reports/                    # Generated analysis reports
├── package.json               # Node.js dependencies
└── eslint.config.mjs          # ESLint configuration
```

## Prerequisites

- **Python**: 3.8 or higher
- **Node.js**: 14 or higher (for JavaScript analysis and VS Code extension)
- **pip**: Python package manager

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/code-quality-agent.git
cd code-quality-agent
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install Python dependencies
pip install radon pylint flake8 google-generativeai python-dotenv
```

### 3. Set Up Node.js Dependencies

```bash
npm install
```

### 4. Configure AI Features (Optional)

To enable AI-powered suggestions, create a `.env` file in the project root:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey).

## Usage

### Analyze Python Code

```bash
python core/analyze.py path/to/your/file.py
```

Example:
```bash
python core/analyze.py samples/sample_project.py
```

### Analyze JavaScript Code

```bash
python core/analyze.py path/to/your/file.js
```

Example:
```bash
python core/analyze.py samples/company_server.js
```

### Output

The tool generates a detailed JSON report containing:
- Language detection
- Lint errors and warnings
- Cyclomatic complexity metrics
- Maintainability index
- Readability feedback
- Overall quality score (0-100)
- AI-generated improvement suggestions

### Example Output

```json
{
  "language": "python",
  "timestamp": "2026-03-02T10:30:00Z",
  "analysis": {
    "lint": {
      "errors": 2,
      "warnings": 5
    },
    "readability": {
      "complexity": 6.5,
      "maintainability_index": 78.3,
      "feedback": ["Consider adding docstrings", "Reduce function length"]
    }
  },
  "quality_score": 75,
  "suggestions": [
    "Fix lint errors with highest severity first",
    "Add concise docstrings to key functions",
    "Reduce cyclomatic complexity via smaller functions"
  ]
}
```

## Quality Score Breakdown

The quality score (0-100) is computed based on:
- **Lint Errors**: Major deductions for errors, moderate for warnings
- **Complexity**: Penalized for high cyclomatic complexity (>10)
- **Maintainability**: Weighted by maintainability index
- **Readability**: Heuristics for docstrings, naming, nesting, and function length

## VS Code Extension

The project includes a VS Code extension for integrated code quality analysis.

### Building the Extension

```bash
cd client/vscode-extension
npm install
npm run compile
```

### Installing the Extension

1. Open VS Code
2. Go to Extensions view (Ctrl+Shift+X)
3. Click "..." menu → "Install from VSIX"
4. Select the generated `.vsix` file

## Configuration

Default configuration is stored in `core/cqrc.defaults.json`. You can modify scoring weights and thresholds:

```json
{
  "scoring": {
    "weight_lint": 0.4,
    "weight_complexity": 0.3,
    "weight_maintainability": 0.2,
    "weight_readability": 0.1
  },
  "thresholds": {
    "max_complexity": 10,
    "min_maintainability": 75
  }
}
```

## Dependencies

### Python
- `radon`: Complexity and maintainability metrics
- `pylint`: Python linting
- `flake8`: Style guide enforcement
- `google-generativeai`: AI suggestions
- `python-dotenv`: Environment variable management

### Node.js
- `eslint`: JavaScript linting
- `escomplex`: JavaScript complexity analysis
- `@eslint/js`: ESLint JavaScript integration
- `globals`: Global variable definitions

## Troubleshooting

### Radon/Pylint/Flake8 Not Found

Ensure the tools are installed:
```bash
pip install radon pylint flake8
```

### ESLint Not Found

Ensure Node.js dependencies are installed:
```bash
npm install
```

### AI Suggestions Not Working

1. Verify your `.env` file contains a valid `GEMINI_API_KEY`
2. Install the required package: `pip install google-generativeai`
3. Check your internet connection (API requires network access)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

ISC License

## Author

Created as a code quality analysis tool for Python and JavaScript projects.

## Acknowledgments

- Uses [Radon](https://radon.readthedocs.io/) for Python metrics
- Uses [ESLint](https://eslint.org/) for JavaScript linting
- Powered by [Google Gemini](https://deepmind.google/technologies/gemini/) for AI suggestions
