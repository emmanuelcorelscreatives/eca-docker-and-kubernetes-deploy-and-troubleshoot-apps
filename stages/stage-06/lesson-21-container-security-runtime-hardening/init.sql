CREATE TABLE IF NOT EXISTS items (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL
);
INSERT INTO items (name, category)
SELECT 'Hardened Catalog API', 'security'
WHERE NOT EXISTS (SELECT 1 FROM items WHERE name = 'Hardened Catalog API');
INSERT INTO items (name, category)
SELECT 'Least-Privilege Container', 'security'
WHERE NOT EXISTS (SELECT 1 FROM items WHERE name = 'Least-Privilege Container');
