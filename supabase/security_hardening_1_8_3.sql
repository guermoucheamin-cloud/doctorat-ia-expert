-- Doctorat IA Expert — durcissement de sécurité 1.8.3
-- Migration additive/idempotente. À exécuter dans Supabase SQL Editor.
-- Elle ne supprime aucune donnée et ne modifie aucun compte.

-- 1) Progression : chaque candidat ne lit/insère/modifie que sa propre ligne.
ALTER TABLE public.candidate_progress ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.candidate_progress FROM anon;
GRANT SELECT, INSERT, UPDATE ON public.candidate_progress TO authenticated;

DROP POLICY IF EXISTS "Users can read their own progress" ON public.candidate_progress;
CREATE POLICY "Users can read their own progress"
  ON public.candidate_progress FOR SELECT TO authenticated
  USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert their own progress" ON public.candidate_progress;
CREATE POLICY "Users can insert their own progress"
  ON public.candidate_progress FOR INSERT TO authenticated
  WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can update their own progress" ON public.candidate_progress;
CREATE POLICY "Users can update their own progress"
  ON public.candidate_progress FOR UPDATE TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Accès de lecture global réservé aux comptes présents dans la liste admin.
DROP POLICY IF EXISTS "Admins can read all candidate progress" ON public.candidate_progress;
CREATE POLICY "Admins can read all candidate progress"
  ON public.candidate_progress FOR SELECT TO authenticated
  USING (EXISTS (
    SELECT 1 FROM public.admin_users a WHERE a.user_id = auth.uid()
  ));

-- 2) Rôles : les clients peuvent uniquement vérifier leur propre statut.
ALTER TABLE public.admin_users ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.admin_users FROM anon, authenticated;
GRANT SELECT ON public.admin_users TO authenticated;
DROP POLICY IF EXISTS "Admins can read their own role" ON public.admin_users;
CREATE POLICY "Admins can read their own role"
  ON public.admin_users FOR SELECT TO authenticated
  USING (auth.uid() = user_id);

-- 3) Suggestions : insertion bornée, lecture réservée aux administrateurs.
ALTER TABLE public.suggestion_box ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.suggestion_box FROM anon, authenticated;
GRANT INSERT ON public.suggestion_box TO anon, authenticated;
GRANT SELECT ON public.suggestion_box TO authenticated;
DROP POLICY IF EXISTS "Anyone can submit an idea" ON public.suggestion_box;
CREATE POLICY "Anyone can submit an idea"
  ON public.suggestion_box FOR INSERT TO anon, authenticated
  WITH CHECK (char_length(btrim(suggestion)) BETWEEN 1 AND 30);
DROP POLICY IF EXISTS "Only admins can read ideas" ON public.suggestion_box;
CREATE POLICY "Only admins can read ideas"
  ON public.suggestion_box FOR SELECT TO authenticated
  USING (EXISTS (
    SELECT 1 FROM public.admin_users a WHERE a.user_id = auth.uid()
  ));

-- 4) Quota de recherche : table inaccessible aux clients; RPC réservée au serveur.
ALTER TABLE public.doctoral_search_usage ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.doctoral_search_usage FROM anon, authenticated;
GRANT ALL ON public.doctoral_search_usage TO service_role;
REVOKE ALL ON FUNCTION public.consume_doctoral_search_quota(uuid)
  FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.consume_doctoral_search_quota(uuid)
  TO service_role;

NOTIFY pgrst, 'reload schema';
