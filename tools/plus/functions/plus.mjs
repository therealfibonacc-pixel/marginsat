/* Says whether a no-ads subscription is still running.
   GET /plus?id=cs_...   ->   {"active": true, "until": 1767225600}
   The id is the Stripe Checkout session a buyer comes back with; it works as their no-ads code.
   Needs STRIPE_KEY: a restricted Stripe key that can only read Checkout Sessions and Subscriptions. */
const ORIGINS = ["https://marginsat.com", "https://www.marginsat.com"];
const RUNNING = ["active", "trialing", "past_due"];

export default async (req) => {
  const origin = req.headers.get("origin");
  const headers = {"content-type": "application/json", "cache-control": "no-store", "vary": "origin",
    "access-control-allow-origin": ORIGINS.includes(origin) ? origin : ORIGINS[0]};
  const send = (status, body) => new Response(JSON.stringify(body), {status, headers});

  const id = new URL(req.url).searchParams.get("id") || "";
  if(!/^cs_(live|test)_[A-Za-z0-9]{10,200}$/.test(id)) return send(400, {error: "bad code"});

  let r;
  try{
    r = await fetch("https://api.stripe.com/v1/checkout/sessions/" + id + "?expand[]=subscription", {headers: {authorization: "Bearer " + process.env.STRIPE_KEY}});
  }catch(e){ return send(502, {error: "try again"}); }
  if(r.status === 404) return send(200, {active: false, until: 0});
  if(!r.ok) return send(502, {error: "try again"});

  const sub = (await r.json()).subscription;
  if(!sub || !RUNNING.includes(sub.status)) return send(200, {active: false, until: 0});
  const item = sub.items && sub.items.data && sub.items.data[0];
  return send(200, {active: true, until: (item && item.current_period_end) || sub.current_period_end || 0});
};

export const config = {path: "/plus"};
