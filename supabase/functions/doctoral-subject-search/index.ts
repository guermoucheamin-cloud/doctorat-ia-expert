import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const corsHeaders = {
  "Access-Control-Allow-Origin": "https://guermoucheamin-cloud.github.io",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: corsHeaders });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders });
  if (req.method !== "POST") return json({ error: "Méthode non autorisée." }, 405);

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const anonKey = Deno.env.get("SUPABASE_ANON_KEY");
  const serviceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const braveKey = Deno.env.get("BRAVE_SEARCH_API_KEY");
  if (!supabaseUrl || !anonKey || !serviceRoleKey || !braveKey) {
    return json({ error: "Configuration serveur incomplète. Vérifiez les secrets Supabase et BRAVE_SEARCH_API_KEY." }, 503);
  }

  const authHeader = req.headers.get("Authorization") || "";
  const token = authHeader.replace(/^Bearer\s+/i, "");
  if (!token) return json({ error: "Connexion candidat requise." }, 401);

  const userClient = createClient(supabaseUrl, anonKey, {
    global: { headers: { Authorization: `Bearer ${token}` } },
    auth: { persistSession: false, autoRefreshToken: false },
  });
  const { data: userData, error: userError } = await userClient.auth.getUser();
  if (userError || !userData.user) return json({ error: "Session invalide. Reconnectez-vous." }, 401);

  let body: { track?: string; track_label?: string; module?: string };
  try { body = await req.json(); } catch { return json({ error: "Corps JSON invalide." }, 400); }
  const track = String(body.track_label || body.track || "").trim().slice(0, 100);
  const moduleName = String(body.module || "").trim().slice(0, 120);
  if (!track || !moduleName) return json({ error: "Filière et module obligatoires." }, 400);

  const admin = createClient(supabaseUrl, serviceRoleKey, {
    auth: { persistSession: false, autoRefreshToken: false },
  });
  const { data: quotaAllowed, error: quotaError } = await admin.rpc("consume_doctoral_search_quota", {
    p_user_id: userData.user.id,
  });
  if (quotaError) {
    console.error("Quota RPC failed", quotaError.message);
    return json({ error: "La limite de recherche n'est pas initialisée. L'administrateur doit exécuter le script SQL fourni." }, 503);
  }
  if (!quotaAllowed) return json({ error: "Limite quotidienne atteinte : 5 recherches par compte et par jour." }, 429);

  const queries = [
    { q: `"sujet concours doctorat" ${track} ${moduleName} Algérie filetype:pdf`, search_lang: "fr" },
    { q: `concours doctorat ${track} ${moduleName} université Algérie candidat forum`, search_lang: "fr" },
    { q: `مسابقة الدكتوراه ${track} ${moduleName} الجزائر pdf`, search_lang: "ar" },
    { q: `موضوع امتحان الدكتوراه ${track} ${moduleName} الجزائر جامعة`, search_lang: "ar" },
  ];

  try {
    const responses = await Promise.all(queries.map(async (item) => {
      const url = new URL("https://api.search.brave.com/res/v1/web/search");
      url.searchParams.set("q", item.q.slice(0, 600));
      url.searchParams.set("country", "DZ");
      url.searchParams.set("search_lang", item.search_lang);
      url.searchParams.set("count", "10");
      url.searchParams.set("result_filter", "web");
      url.searchParams.set("text_decorations", "false");
      const response = await fetch(url, {
        headers: { "Accept": "application/json", "X-Subscription-Token": braveKey },
      });
      if (!response.ok) {
        const detail = await response.text();
        console.error("Brave API error", response.status, detail.slice(0, 500));
        throw new Error(response.status === 429 ? "Limite temporaire du moteur de recherche atteinte." : "Erreur du moteur de recherche externe.");
      }
      return await response.json();
    }));

    const unique = new Map<string, Record<string, unknown>>();
    for (const response of responses) {
      for (const result of response?.web?.results || []) {
        if (!result?.url || !/^https?:\/\//i.test(result.url)) continue;
        const url = String(result.url);
        if (unique.has(url)) continue;
        let domain = "";
        try { domain = new URL(url).hostname.replace(/^www\./, ""); } catch { /* ignore malformed host */ }
        const institutional = /\.dz$/i.test(domain) || /univ|universite|university|edu\.|gov\.|researchgate/i.test(domain);
        const text = `${result.title || ""} ${result.description || ""}`;
        const yearMatch = text.match(/\b(20(?:0\d|1\d|2[0-6]))\b/);
        unique.set(url, {
          title: String(result.title || "Document sans titre").slice(0, 300),
          url,
          description: String(result.description || "").replace(/<[^>]*>/g, "").slice(0, 900),
          domain,
          source_type: institutional ? "institutional" : "community",
          year: yearMatch?.[1] || null,
        });
      }
    }
    const results = Array.from(unique.values()).slice(0, 30);
    return json({ results, quota_remaining: 4 });
  } catch (error) {
    console.error("Doctoral subject search failed", error);
    return json({ error: error instanceof Error ? error.message : "Recherche impossible." }, 502);
  }
});
