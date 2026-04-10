type Props = {
  assignment: string;
  setAssignment: (v: string) => void;
  schemaSql: string;
  setSchemaSql: (v: string) => void;
  seedSql: string;
  setSeedSql: (v: string) => void;
  learnerSql: string;
  setLearnerSql: (v: string) => void;
};

export function AssignmentPanel(props: Props) {
  return (
    <section className="card">
      <h2>Assignment Workspace</h2>
      <label>Assignment Prompt</label>
      <textarea value={props.assignment} onChange={(e) => props.setAssignment(e.target.value)} rows={4} />
      <label>Schema SQL (CREATE TABLE ...)</label>
      <textarea value={props.schemaSql} onChange={(e) => props.setSchemaSql(e.target.value)} rows={6} />
      <label>Seed SQL (INSERT ...)</label>
      <textarea value={props.seedSql} onChange={(e) => props.setSeedSql(e.target.value)} rows={4} />
      <label>Your SQL Answer</label>
      <textarea value={props.learnerSql} onChange={(e) => props.setLearnerSql(e.target.value)} rows={5} />
    </section>
  );
}
