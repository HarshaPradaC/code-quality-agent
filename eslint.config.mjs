{
  "env": { "es2021": true, "node": true },
  "extends": "eslint:recommended",
  "parserOptions": { "ecmaVersion": 12 },
  "rules": {
    "no-var": "warn",
    "no-unused-vars": "warn",
    "no-eval": "error",
    "camelcase": "warn",
    "max-len": ["warn", { "code": 100 }]
  }
}
