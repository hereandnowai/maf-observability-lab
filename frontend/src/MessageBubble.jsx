// Draws one message. Your messages sit on the right, the agent's on the left.

function label(role) {
  if (role === "user") return "You";
  if (role === "error") return "Problem";
  return "PolicyHelper";
}

export default function MessageBubble({ role, text }) {
  return (
    <div className={`row row-${role}`}>
      <div className={`bubble bubble-${role}`}>
        <span className="who">{label(role)}</span>
        <p>{text}</p>
      </div>
    </div>
  );
}
