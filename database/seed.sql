-- ============================================================================
-- LUVIO DEVELOPMENT SEED DATA (DEVELOPMENT ONLY — DO NOT RUN IN PRODUCTION)
-- ============================================================================

INSERT INTO public.interests (name, category, icon) VALUES
  ('Music', 'arts', 'bi-music-note-beamed'),
  ('Movies', 'entertainment', 'bi-film'),
  ('Sports', 'active', 'bi-trophy'),
  ('Travel', 'lifestyle', 'bi-airplane'),
  ('Technology', 'career', 'bi-cpu'),
  ('Food', 'lifestyle', 'bi-cup-hot'),
  ('Reading', 'mind', 'bi-book'),
  ('Fitness', 'active', 'bi-heart-pulse'),
  ('Art', 'arts', 'bi-palette'),
  ('Photography', 'arts', 'bi-camera'),
  ('Gaming', 'entertainment', 'bi-controller'),
  ('Nature', 'active', 'bi-tree'),
  ('Cooking', 'lifestyle', 'bi-egg-fried'),
  ('Dancing', 'arts', 'bi-stars'),
  ('Volunteering', 'community', 'bi-people-fill'),
  ('Pets', 'lifestyle', 'bi-suit-heart')
ON CONFLICT (name) DO NOTHING;

-- Note: Sample user profiles should be created through Supabase Auth or the
-- backend CLI seed script (`python backend/seed_dev.py`) so password hashes
-- and Auth identities remain consistent and never store plaintext passwords.
