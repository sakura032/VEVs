import ReservedModuleCard from "../../../shared/components/common/ReservedModuleCard";
import SectionCard from "../../../shared/components/common/SectionCard";
import PageHero from "../../../shared/components/layout/PageHero";
import { RESERVED_MODULES } from "../constants/modules";

export default function WorkspacePlaceholder() {
  return (
    <div className="app-shell">
      <PageHero
        eyebrow="Workspace"
        title="Project Workspace"
        description="This shell now acts as the clean frontend entry point for the upcoming ligand-receptor specificity workflow. The retired vesicle explorer is gone, and new capabilities should land as explicit feature modules."
      />

      <main className="workspace-placeholder-grid">
        <SectionCard
          title="Current role"
          subtitle="A stable placeholder route while the first ligand-receptor page is designed."
        >
          <div className="panel-stack">
            <p className="workspace-copy">
              The frontend is now organized around explicit feature boundaries and no longer carries
              the old vesicle data viewer, structure parsers, or retired dataset routes.
            </p>
            <p className="workspace-copy">
              When the first deep learning workflow is ready, it should land as its own feature
              module and page instead of being mixed into this placeholder.
            </p>
          </div>
        </SectionCard>

        <SectionCard
          title="Module map"
          subtitle="Planned expansion points for the ligand-receptor product surface."
        >
          <div className="panel-stack">
            {RESERVED_MODULES.map((module) => (
              <div key={module.name} className="workspace-module-row">
                <ReservedModuleCard name={module.name} note={module.note} />
                <p className="workspace-copy">{module.description}</p>
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard
          title="Delivery rules"
          subtitle="Recommended constraints for the next business page."
        >
          <ul className="workspace-rules">
            <li>Route pages assemble features, but do not own ligand-receptor data shaping logic.</li>
            <li>Each business module should keep its own hooks, services, constants, and components.</li>
            <li>Shared and lib folders stay generic and must not absorb LR-only behavior too early.</li>
          </ul>
        </SectionCard>
      </main>
    </div>
  );
}
