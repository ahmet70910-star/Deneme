import { Hero } from "@/components/home/Hero";
import { FeaturedProducts } from "@/components/home/FeaturedProducts";
import { Categories } from "@/components/home/Categories";
import { MarketplaceIntegration } from "@/components/home/MarketplaceIntegration";
import { Features } from "@/components/home/Features";

export default function Home() {
  return (
    <div className="flex flex-col">
      <Hero />
      <Categories />
      <FeaturedProducts />
      <MarketplaceIntegration />
      <Features />
    </div>
  );
}
