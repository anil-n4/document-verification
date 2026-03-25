import Navbar from './components/Navbar'
import Hero from './components/Hero'
import TrustedStrip from './components/TrustedStrip'
import Features from './components/Features'
import HowItWorks from './components/HowItWorks'
import UploadSection from './components/UploadSection'
import StatsBanner from './components/StatsBanner'
import CtaSection from './components/CtaSection'
import Footer from './components/Footer'

export default function App() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <TrustedStrip />
        <Features />
        <HowItWorks />
        <UploadSection />
        <StatsBanner />
        <CtaSection />
      </main>
      <Footer />
    </>
  )
}
