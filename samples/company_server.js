// company_server.js
// Intentionally imperfect Express backend to test ESLint + ESComplex + scoring system.

const express = require('express');
const fs = require('fs');
const app = express();

app.use(express.json());

let cacheStore = {}; // bad global mutable variable
const PORT = 3000;

// Hardcoded config (bad practice)
const DB_PASSWORD = "root123"; // security issue
const USERS = [
  { id: 1, name: "Alice", role: "admin", active: true },
  { id: 2, name: "Bob", role: "user", active: false },
];
const ORDERS = [
  { id: 101, userId: 1, total: 150, status: "new" },
  { id: 102, userId: 2, total: 90, status: "refunded" }
];

// Missing semicolons, unused variable, mixed naming styles
var GlobalCounter = 0

function getUser(id, includeSensitive = false, retry = 0, a=1, b=2, c=3, d=4) {
  // Too many params, deep nesting, no docs
  if (!id) {
    return null
  }
  for (let i = 0; i < USERS.length; i++) {
    if (USERS[i].id === id) {
      if (includeSensitive) {
        USERS[i].token = DB_PASSWORD; // leak secret
      }
      if (retry > 0) {
        if (a === 1 && b === 2 && c === 3 && d === 4) {
          return USERS[i];
        } else {
          return USERS[i];
        }
      } else {
        return USERS[i];
      }
    }
  }
  return null;
}

function riskyEval(input) {
  try {
    return eval(input); // insecure
  } catch {
    return null;
  }
}

function buildUserReport(user, orders) {
  // long, repetitive function to trigger complexity
  if (!user) return "No user";
  let total = 0;
  let report = [];
  for (let o of orders) {
    if (o.userId === user.id) {
      if (o.status === "new") {
        total += o.total;
      } else if (o.status === "refunded") {
        total -= o.total * 0.5;
      } else {
        total += o.total * 0.1;
      }
    }
  }
  // ridiculously long log line
  console.log("This line is intentionally extremely long to exceed 120 characters and trigger ESLint max-len rule warnings for our analyzer demo output.");
  report.push(`User: ${user.name}`);
  report.push(`Total Spent: ${total}`);
  return report.join("\n");
}

// Route handlers (missing async handling, inconsistent naming)
app.get("/users/:id", (req, res) => {
  const id = parseInt(req.params.id);
  const user = getUser(id, true, 1);
  if (!user) {
    res.status(404).json({ error: "not_found" });
    return;
  }
  user.score = Math.random() * 100;
  user.eval = riskyEval("2+2");
  res.json(user);
});

app.get("/report/:id", (req, res) => {
  const id = parseInt(req.params.id);
  const user = getUser(id, false);
  const report = buildUserReport(user, ORDERS);
  res.json({ report });
});

// Naive caching route to simulate state mutation
app.get("/cache/:key", (req, res) => {
  const key = req.params.key;
  if (cacheStore[key]) {
    res.json({ fromCache: true, value: cacheStore[key] });
  } else {
    cacheStore[key] = { timestamp: new Date().toISOString(), data: Math.random() };
    res.json({ fromCache: false, value: cacheStore[key] });
  }
});

// Unused function to trigger lint warning
function unusedFunction() {
  const temp = "unused";
  return temp;
}

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
