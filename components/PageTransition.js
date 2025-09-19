import { useEffect, useState } from "react";
import { useRouter } from "next/router";

export default function PageTransition({ children }) {
  const router = useRouter();
  const [transitioning, setTransitioning] = useState(false);

  useEffect(() => {
    const handleStart = () => {
      console.log("Transição de página INICIADA");
      setTransitioning(true);
    };
    const handleComplete = () => {
      console.log("Transição de página FINALIZADA");
      setTransitioning(false);
    };

    router.events.on("routeChangeStart", handleStart);
    router.events.on("routeChangeComplete", handleComplete);
    router.events.on("routeChangeError", handleComplete);

    return () => {
      router.events.off("routeChangeStart", handleStart);
      router.events.off("routeChangeComplete", handleComplete);
      router.events.off("routeChangeError", handleComplete);
    };
  }, [router]);

  return (
    <div className={transitioning ? "page-transition" : ""}>
      {children}
      <style jsx global>{`
        .page-transition {
          animation: mask-slide 0.7s cubic-bezier(0.4, 0, 0.2, 1);
        }
        @keyframes mask-slide {
          0% {
            -webkit-mask: linear-gradient(90deg, #000 25%, #000000e6 50%, #00000000) 150% 0 / 400% no-repeat;
            mask: linear-gradient(90deg, #000 25%, #000000e6 50%, #00000000) 150% 0 / 400% no-repeat;
            opacity: 0.2;
          }
          100% {
            -webkit-mask: linear-gradient(90deg, #000 25%, #000000e6 50%, #00000000) 0 / 400% no-repeat;
            mask: linear-gradient(90deg, #000 25%, #000000e6 50%, #00000000) 0 / 400% no-repeat;
            opacity: 1;
          }
        }
      `}</style>
    </div>
  );
}