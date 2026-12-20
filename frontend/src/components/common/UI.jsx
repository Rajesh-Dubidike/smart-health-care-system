export const Loading=()=> <div className="state">Loading your health information…</div>;
export const ErrorState=({error,retry})=><div className="state error">{error}<button onClick={retry}>Try again</button></div>;
export const Empty=({children})=><div className="empty">{children}</div>;
export const Badge=({children})=><span className={`badge ${String(children).toLowerCase()}`}>{children}</span>;
export const Card=({title,children,action})=><section className="card"><div className="card-head"><h2>{title}</h2>{action}</div>{children}</section>;
