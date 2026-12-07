// Supabase Edge Function: ai-tutor
// Secrets required: OPENAI_API_KEY. Optional: OPENAI_MODEL (defaults to gpt-6-luna).
// SUPABASE_URL, SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const corsHeaders = {
  "Access-Control-Allow-Origin": "https://guermoucheamin-cloud.github.io",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};

const allowedTracks = new Set([
  "ia", "ro", "communes", "all", "maths_appliquees", "algorithmique",
  "bases_donnees", "reseaux", "genie_logiciel", "systemes", "biologie",
  "chimie", "physique", "maths", "electronique",
]);

function json(status: number, body: Record<string, unknown>) {
  return new Response(JSON.stringify(body), { status, headers: corsHeaders });
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders });
  if (req.method !== "POST") return json(405, { error: "Méthode non autorisée." });

  const origin = req.headers.get("origin") ?? "";
  if (origin !== "https://guermoucheamin-cloud.github.io") {
    return json(403, { error: "Origine non autorisée." });
  }

  const authHeader = req.headers.get("Authorization") ?? "";
  const token = authHeader.startsWith("Bearer ") ? authHeader.slice(7) : "";
  if (!token) return json(401, { error: "Connexion requise pour le tuteur IA externe." });

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const anonKey = Deno.env.get("SUPABASE_ANON_KEY");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const openAiKey = Deno.env.get("OPENAI_API_KEY");
  const model = Deno.env.get("OPENAI_MODEL") || "gpt-6-luna";
  if (!supabaseUrl || !anonKey || !serviceKey) {
    return json(503, { error: "Configuration Supabase Edge Function incomplète." });
  }
  if (!openAiKey) {
    return json(503, { error: "Le tuteur IA externe n'est pas encore activé. Le mode local reste disponible." });
  }

  try {
    const userClient = createClient(supabaseUrl, anonKey, {
      global: { headers: { Authorization: `Bearer ${token}` } },
      auth: { persistSession: false, autoRefreshToken: false },
    });
    const { data: userData, error: userError } = await userClient.auth.getUser(token);
    if (userError || !userData.user) return json(401, { error: "Session invalide ou expirée." });

    const payload = await req.json();
    const question = typeof payload?.question === "string" ? payload.question.trim() : "";
    const track = typeof payload?.track === "string" && allowedTracks.has(payload.track) ? payload.track : "all";
    if (!question || question.length > 1500) {
      return json(400, { error: "La question doit contenir entre 1 et 1 500 caractères." });
    }

    const adminClient = createClient(supabaseUrl, serviceKey, {
      auth: { persistSession: false, autoRefreshToken: false },
    });
    const { data: allowed, error: quotaError } = await adminClient.rpc("consume_ai_tutor_quota", {
      p_user_id: userData.user.id,
      p_daily_limit: 15,
    });
    if (quotaError) {
      console.error("AI quota check failed:", quotaError.message);
      return json(503, { error: "Le contrôle du quota IA est indisponible. Réessaie plus tard." });
    }
    if (allowed !== true) return json(429, { error: "Quota quotidien atteint : 15 questions IA par jour et par compte." });

    const weakTopics = Array.isArray(payload?.context?.weakTopics)
      ? payload.context.weakTopics.slice(0, 5).map((item: Record<string, unknown>) => ({
          topic: String(item.topic ?? "").slice(0, 100),
          attempts: Math.max(0, Math.min(10000, Number(item.attempts) || 0)),
          accuracy: Math.max(0, Math.min(100, Number(item.accuracy) || 0)),
        }))
      : [];

    const systemPrompt = `Tu es un tuteur pédagogique spécialisé dans la préparation aux concours de doctorat en Algérie. Réponds en français, avec précision et au niveau universitaire/doctoral. Parcours du candidat : ${track}. Si utile, structure la réponse en définition, explication, exemple, limites et mini-question de vérification. Distingue les faits établis des simplifications. N'invente ni références bibliographiques, ni résultats, ni consignes officielles. Si la question manque de contexte, indique l'hypothèse retenue. Utilise les thèmes faibles ci-dessous uniquement pour personnaliser les conseils, sans révéler ni demander d'identité. Thèmes à renforcer : ${JSON.stringify(weakTopics)}. Ne prétends pas connaître les données privées du candidat.`;

    const aiResponse = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${openAiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model,
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: question },
        ],
        reasoning_effort: "none",
        max_completion_tokens: 650,
      }),
    });
    if (!aiResponse.ok) {
      const detail = await aiResponse.text();
      console.error("AI provider error:", aiResponse.status, detail.slice(0, 500));
      return json(502, { error: "Le fournisseur IA est momentanément indisponible. Le mode local reste utilisable." });
    }
    const result = await aiResponse.json();
    const answer = result?.choices?.[0]?.message?.content;
    if (typeof answer !== "string" || !answer.trim()) {
      return json(502, { error: "Réponse IA vide. Réessaie avec une question plus précise." });
    }
    return json(200, { answer: answer.trim(), model, quota: { dailyLimit: 15 } });
  } catch (error) {
    console.error("ai-tutor request failed:", error instanceof Error ? error.message : "unknown error");
    return json(500, { error: "Une erreur est survenue pendant le traitement de la question." });
  }
});
