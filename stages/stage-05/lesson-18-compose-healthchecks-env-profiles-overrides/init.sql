CREATE TABLE IF NOT EXISTS items (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL
);
INSERT INTO items (name, category) VALUES
  ('Docker Engine 29 Guide', 'containers'),
  ('Private Network Blueprint', 'networking');
