import { useState } from "react";
import { FiArrowLeft } from "react-icons/fi";
import styles from "./PaymentDetails.module.scss";
import { useEffect } from "react";
import { api } from "../../api/client";

const MONTHS = [
  "Januar",
  "Februar",
  "Mart",
  "April",
  "Maj",
  "Jun",
  "Jul",
  "Avgust",
  "Septembar",
  "Oktobar",
  "Novembar",
  "Decembar",
];
const currentYear = new Date().getFullYear();
const YEARS = Array.from({ length: 6 }, (_, i) => currentYear + i);

const PaymentDetails = ({
  setPage,
  reportId,
  year,
  month,
  setYear,
  setMonth,
  response,
  setResponse,
}) => {
  const [report, setReport] = useState(null);
  const [payments, setPayments] = useState([]);
  const [payedToAccount, setPayedToAccount] = useState("");
  const [isDeleted, setIsDeleted] = useState(false);

  useEffect(() => {
    setPayedToAccount(report?.payed_to_driver ?? "");
  }, [report]);

  useEffect(() => {
    const fetchPayemnts = async () => {
      const params = new URLSearchParams();
      if (year) params.set("year", year);
      if (month) params.set("month", month);

      await api
        .get(
          `/api/payment-driver-reports/${reportId}/driver-payments?${params}`,
        )
        .then((res) => {
          setPayments(res);
        })
        .catch((err) => console.log(err));
    };

    const fetchReport = async () => {
      const params = new URLSearchParams();
      if (year) params.set("year", year);
      if (month) params.set("month", month);

      await api
        .get(`/api/payment-driver-reports/${reportId}?${params}`)
        .then((res) => {
          setReport(res);
        })
        .catch((err) => console.log(err));
    };

    fetchPayemnts();
    fetchReport();
  }, [year, month, response, isDeleted]);

  const deleteRow = async (id) => {
    await api
      .delete(`/api/payment-driver/${id}/`)
      .then(() => {
        setIsDeleted((prev) => !prev);
      })
      .catch((err) => console.log(err));
  };

  const onSubmitReport = async (e) => {
    e.preventDefault();
    if (!year || !month) {
      return;
    }

    const params = new URLSearchParams();
    params.set("year", year);
    params.set("month", month);

    const payload = {
      amount: payedToAccount,
    };

    api
      .post(
        `/api/payment-driver-reports/${reportId}/payed-to-account-create/?${params}`,
        payload,
      )
      .then((res) => {
        setResponse(res);
      })
      .catch((err) => console.log(err));
  };

  const onSubmitHandler = async (e) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);

    const downPayment = fd.get("down_payment");
    const amount = fd.get("amount");

    if (!downPayment && !amount) {
      return;
    }

    const date = `${year}-${String(month).padStart(2, "0")}-01`;

    const payload = {
      report: reportId,
      note: fd.get("note"),
      relation: fd.get("relation"),
      laps: fd.get("laps") || 1,
      agency: fd.get("agency"),
      vehicle: fd.get("vehicle"),
      down_payment: fd.get("down_payment") || 0,
      amount: fd.get("amount") || 0,
      date: date,
    };

    api
      .post(`/api/payment-driver/`, payload)
      .then((res) => {
        setResponse(res);
      })
      .catch((err) => console.log(err));
  };

  if (!report) {
    return <h2>Loading ...</h2>;
  }

  return (
    <div>
      <button
        className={styles.backLink}
        type="button"
        onClick={() => setPage("")}
      >
        <FiArrowLeft />
        Povratak na listu
      </button>

      <h2 className={styles.h2}>Mjesečni evidencija i obračun vozača</h2>
      <h4 className={styles.h3}>
        {report?.driver?.first_name} {report?.driver?.last_name}
      </h4>

      <div className={styles.filter}>
        <select
          className={styles.select}
          value={month}
          onChange={(e) => setMonth(e.target.value)}
        >
          <option value="">Svi mjeseci</option>
          {MONTHS.map((name, i) => (
            <option key={name} value={i + 1}>
              {name}
            </option>
          ))}
        </select>

        <select
          className={styles.select}
          value={year}
          onChange={(e) => setYear(e.target.value)}
        >
          <option value="">Sve godine</option>
          {YEARS.map((y) => (
            <option key={y} value={y}>
              {y}
            </option>
          ))}
        </select>
      </div>
      <form className={styles.form} onSubmit={(e) => onSubmitReport(e)}>
        <div className={styles.inputContainer}>
          <label htmlFor="down_payment">Akontacija</label>
          <input
            className={styles.input}
            type="number"
            name="down_payment"
            disabled
            placeholder={report?.down_payment}
          />
        </div>
        <div className={styles.inputContainer}>
          <label htmlFor="payed_to_account">Uplaceno na racun</label>
          <input
            id="payed_to_account"
            className={styles.input}
            type="number"
            step="0.01"
            min="0"
            name="payed_to_account"
            value={payedToAccount}
            onChange={(e) => setPayedToAccount(e.target.value)}
          />
        </div>
        <div className={styles.inputContainer}>
          <label htmlFor="total_payed_to_driver">Ukupno uplaceno</label>
          <input
            className={styles.input}
            type="number"
            name="total_payed_to_driver"
            disabled
            placeholder={report?.total_payed_to_driver}
          />
        </div>
        <div className={styles.inputContainer}>
          <label htmlFor="total_amount">Ukupno voznje</label>
          <input
            className={styles.input}
            type="number"
            name="total_amount"
            disabled
            placeholder={report?.total_amount}
          />
        </div>
        <div className={styles.inputContainer}>
          <label htmlFor="left_to_pay">Preostalo za uplatu</label>
          <input
            className={styles.input}
            type="number"
            name="left_to_pay"
            disabled
            placeholder={report?.left_to_pay}
          />
        </div>
        <button className={styles.btn} type="submit">
          Dodaj
        </button>
      </form>
      <form className={styles.form} onSubmit={(e) => onSubmitHandler(e)}>
        <input
          placeholder="Opis"
          className={styles.input}
          type="text"
          name="note"
        />
        <input
          className={styles.input}
          type="text"
          placeholder="Relacija"
          name="relation"
        />
        <input
          placeholder="Krugovi"
          className={styles.input}
          type="number"
          name="laps"
        />
        <input
          placeholder="Agencija"
          className={styles.input}
          type="text"
          name="agency"
        />
        <input
          placeholder="Vozilo"
          className={styles.input}
          type="text"
          name="vehicle"
        />
        <input
          className={styles.inputAmount}
          type="number"
          name="down_payment"
          step="0.01"
          min="0"
          placeholder="Akontacija 0.00"
        />
        <input
          className={styles.inputAmount}
          type="number"
          name="amount"
          step="0.01"
          min="0"
          placeholder="Iznos 0.00"
        />
        <button className={styles.btn} type="submit">
          Dodaj
        </button>
      </form>
      <div className={styles.tableLayout}>
        <div className={styles.table}>
          <div className={`${styles.tableHead} ${styles.tableRow}`}>
            <p>Opis</p>
            <p>Relacija</p>
            <p>Krugovi</p>
            <p>Agencija</p>
            <p>Vozilo</p>
            <p>Akontacija</p>
            <p>Iznos</p>
            <p>Obriši</p>
          </div>
          {payments?.map((r) => {
            return (
              <div key={r.id} className={styles.tableRow}>
                <p>{r.note}</p>
                <p>{r.relation}</p>
                <p>{r.laps}</p>
                <p>{r.agency}</p>
                <p>{r.vehicle}</p>
                <p>{r.down_payment} €</p>
                <p>{r.amount} €</p>
                <p>
                  <svg
                    onClick={() => deleteRow(r.id)}
                    style={{ cursor: "pointer" }}
                    viewBox="0 0 24 24"
                    width="18"
                    height="18"
                    fill="none"
                    stroke="#ec4764"
                    strokeWidth="1.8"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M4 7h16" />
                    <path d="M10 11v6M14 11v6" />
                    <path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12" />
                    <path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2" />
                  </svg>
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default PaymentDetails;
