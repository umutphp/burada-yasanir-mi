import Routes from './routes';
export const dynamic = 'force-dynamic';
export default async function Pilot(){
  const res = await fetch((process.env.API_ORIGIN || 'http://127.0.0.1:8000')+'/pilot',
    {cache:'no-store',signal:AbortSignal.timeout(9000)}).catch(()=>null);
  if(!res?.ok) return <main lang="tr">Pilot verileri hazır değil. <a href="/pilot">Yeniden dene</a></main>;
  return <Routes data={await res.json()} />;
}
