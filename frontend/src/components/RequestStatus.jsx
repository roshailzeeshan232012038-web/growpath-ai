const LABELS = {
  pending: { text: "Waiting for parent", icon: "⏳" },
  approved: { text: "Approved", icon: "✅" },
  rejected: { text: "Not this time", icon: "❌" },
};

// A small coloured label for a reward request.
function RequestStatus({ status }) {
  const label = LABELS[status] || LABELS.pending;
  return (
    <span className={`request-status request-${status}`}>
      {label.icon} {label.text}
    </span>
  );
}

export default RequestStatus;
