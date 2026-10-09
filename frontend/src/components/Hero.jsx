import { ShieldCheck} from "lucide-react";

export default function Hero() {
  return (
    <section className="text-center mb-8">

      <div className="flex justify-center items-center gap-4 mb-6">

        <div className="bg-blue-600 p-4 rounded-2xl shadow-lg">
          <ShieldCheck size={42} className="text-white" />
        </div>

        <h1 className="text-4xl font-extrabold text-white">
          Construction Contract Risk Analyzer
        </h1>

      </div>

      <p className="text-lg text-slate-400 max-w-3xl mx-auto leading-8">
        AI-powered analysis of construction contract clauses using
        Machine Learning and Large Language Models.
      </p>

      

    </section>
  );
}