import { FiShield, FiTruck, FiCreditCard, FiHeadphones } from "react-icons/fi";

const features = [
  {
    icon: FiShield,
    title: "Güvenli Alışveriş",
    description: "256-bit SSL sertifikası ile güvenli ödeme"
  },
  {
    icon: FiTruck,
    title: "Hızlı Kargo",
    description: "Türkiye'nin her yerine hızlı teslimat"
  },
  {
    icon: FiCreditCard,
    title: "Kolay Ödeme",
    description: "Taksit seçenekleri ve güvenli ödeme"
  },
  {
    icon: FiHeadphones,
    title: "7/24 Destek",
    description: "Uzman ekibimiz her zaman yanınızda"
  }
];

export function Features() {
  return (
    <section className="py-16 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <div key={index} className="text-center">
                <div className="flex items-center justify-center mb-4">
                  <div className="bg-primary-100 rounded-full p-4">
                    <Icon className="w-8 h-8 text-primary-600" />
                  </div>
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
