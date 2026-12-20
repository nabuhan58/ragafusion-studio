import { createFileRoute } from "@tanstack/react-router";

import { Studio } from "@/components/studio/Studio";

/** The generator studio. The landing claim sends `/` here. */
const StudioPage = () => <Studio />;

export const Route = createFileRoute("/studio")({
  staticData: { landing: true },
  component: StudioPage,
});
