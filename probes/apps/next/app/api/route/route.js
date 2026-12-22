export async function GET() { return Response.json({}); }
export async function POST(q) { return Response.json({ size: (await q.json()).a.length }); }
