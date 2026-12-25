import ReactDOM from "react-dom/client";

import PaymentList from "../components/paymentList/PaymentList";

const paymentListPage = document.getElementById("paymentListPage");

if (paymentListPage) {
  ReactDOM.createRoot(paymentListPage).render(<PaymentList />);
}
