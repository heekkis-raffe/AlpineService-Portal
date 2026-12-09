CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

GRANT CONNECT ON DATABASE alpine TO api_user;
GRANT USAGE ON SCHEMA public TO api_user;

GRANT SELECT, INSERT, UPDATE, DELETE
ON items
TO api_user;

GRANT USAGE, SELECT
ON SEQUENCE items_id_seq
TO api_user;

INSERT INTO items (name, description) VALUES
  ('Beispiel 1', 'Erster Testdatensatz'),
  ('Beispiel 2', 'Zweiter Testdatensatz');
