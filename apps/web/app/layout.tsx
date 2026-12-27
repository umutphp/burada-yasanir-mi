import type { ReactNode } from 'react';
export const metadata = {title: 'Burada Yaşanır mı?'};
export default function Layout({children}: {children: ReactNode}) {
  return <html lang="tr"><body style={{margin:0}}>{children}</body></html>;
}
