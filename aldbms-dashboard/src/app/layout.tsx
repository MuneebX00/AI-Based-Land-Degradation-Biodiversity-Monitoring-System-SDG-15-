import type { Metadata } from 'next';
import './globals.css';
import { DataProvider } from '@/context/DataContext';
import Sidebar from '@/components/Sidebar';

export const metadata: Metadata = {
  title: 'Punjab Land Health Monitor | ALDBMS',
  description: 'AI-Based Land Degradation & Biodiversity Monitoring System — SDG 15: Life on Land. Monitor land health across Punjab, Pakistan.',
  keywords: ['land degradation', 'NDVI', 'Punjab', 'SDG 15', 'biodiversity', 'Pakistan'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body>
        <DataProvider>
          <div className="app-layout">
            <Sidebar />
            <main className="main-content">
              {children}
            </main>
          </div>
        </DataProvider>
      </body>
    </html>
  );
}
