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
  const tavilyKey = Deno.env.get("TAVILY_API_KEY");
  if (!supabaseUrl || !anonKey || !serviceRoleKey || !tavilyKey) {
    return json({ error: "Configuration serveur incomplète. Vérifiez les secrets Supabase et TAVILY_API_KEY." }, 503);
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

  // Refuse oversized payloads before parsing JSON to limit memory/CPU abuse.
  const contentLength = Number(req.headers.get("content-length") || "0");
  if (Number.isFinite(contentLength) && contentLength > 8192) {
    return json({ error: "Requête trop volumineuse." }, 413);
  }
  let rawBody = "";
  try { rawBody = await req.text(); } catch { return json({ error: "Corps de requête illisible." }, 400); }
  if (new TextEncoder().encode(rawBody).byteLength > 8192) {
    return json({ error: "Requête trop volumineuse." }, 413);
  }
  let body: { track?: string; track_label?: string; module?: string; language?: string };
  try {
    const parsed: unknown = JSON.parse(rawBody);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      return json({ error: "Corps JSON invalide." }, 400);
    }
    body = parsed as typeof body;
  } catch { return json({ error: "Corps JSON invalide." }, 400); }
  const track = String(body.track_label || body.track || "").trim().slice(0, 100);
  const moduleName = String(body.module || "").trim().slice(0, 120);
  const language = ["fr", "ar", "en"].includes(String(body.language || "fr")) ? String(body.language || "fr") : "fr";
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

  const querySets: Record<string, string[]> = {
    fr: [`"sujet concours doctorat" ${track} ${moduleName} université Algérie filetype:pdf`, `concours doctorat ${track} ${moduleName} université الجزائر`, `sujet examen doctorat ${track} ${moduleName} linguistique université`],
    en: [`"PhD entrance exam" ${track} ${moduleName} university Algeria filetype:pdf`, `doctoral entrance examination ${track} ${moduleName} linguistics university`, `past PhD admission exam questions ${track} ${moduleName} university`],
    ar: [`"موضوع مسابقة الدكتوراه" ${track} ${moduleName} الجزائر جامعة pdf`, `امتحان الدكتوراه ${track} ${moduleName} جامعة الجزائر`, `مواضيع مسابقات الدكتوراه ${track} ${moduleName} لسانيات`]
  };
  const queries = querySets[language].map(q => ({ q }));

  try {
    const responses = await Promise.all(queries.map(async (item) => {
      const response = await fetch("https://api.tavily.com/search", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify({
          api_key: tavilyKey,
          query: item.q.slice(0, 600),
          search_depth: "basic",
          topic: "general",
          max_results: 10,
          include_answer: false,
          include_raw_content: false,
        }),
      });
      if (!response.ok) {
        const detail = await response.text();
        console.error("Tavily API error", response.status, detail.slice(0, 500));
        throw new Error(response.status === 429 ? "Quota Tavily atteint ou limite temporaire du moteur de recherche." : "Erreur du moteur de recherche externe.");
      }
      return await response.json();
    }));

    const unique = new Map<string, Record<string, unknown>>();
    for (const response of responses) {
      for (const result of response?.results || []) {
        if (!result?.url || !/^https?:\/\//i.test(result.url)) continue;
        const url = String(result.url);
        if (unique.has(url)) continue;
        let domain = "";
        try { domain = new URL(url).hostname.replace(/^www\./, ""); } catch { /* ignore malformed host */ }
        const institutional = /\.dz$/i.test(domain) || /univ|universite|university|edu\.|gov\.|researchgate/i.test(domain);
        const text = `${result.title || ""} ${result.content || ""}`;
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
