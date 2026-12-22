import { cookies } from 'next/headers';
async function go(f) { 'use server'; (await cookies()).set('len', String(f.get('a').length)); }
export default function P() { return <form action={go}><input name="a" /></form>; }
