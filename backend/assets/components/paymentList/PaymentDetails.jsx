import { useState } from "react";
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
  const [reports, setReports] = useState([]);

  useEffect(() => {
    const fetchReport = async () => {
      const params = new URLSearchParams();
      if (year) params.set("year", year);
      if (month) params.set("month", month);

      await api
        .get(
          `/api/payment-driver-reports/${reportId}/driver-payments?${params}`,
        )
        .then((res) => {
          setReports(res);
        })
        .catch((err) => console.log(err));
    };

    fetchReport();
  }, [year, month, response]);

  const onSubmitHandler = async (e) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);

    const downPayment = fd.get("down_payment");
    const amount = fd.get("amount");

    if (!downPayment && !amount) {
      console.log("none");
      return;
    }
    const date = `${year}-${String(month).padStart(2, "0")}-01`;

    const payload = {
      report: reportId,
      note: fd.get("note"),
      relation: fd.get("relation"),
      laps: fd.get("laps"),
      agency: fd.get("agency"),
      vehicle: fd.get("vehicle"),
      down_payment: fd.get("down_payment"),
      amount: fd.get("amount"),
      date: date,
    };

    api
      .post(`/api/payment-driver/`, payload)
      .then((res) => {
        setResponse(res);
      })
      .catch((err) => console.log(err));
  };

  return (
    <div>
      <button
        className={styles.backButton}
        type="button"
        onClick={() => setPage("")}
      >
        Povratak na listu
      </button>
      <h2 className={styles.h2}>Mjesečni evidencija i obračun vozača</h2>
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
          </div>
          {reports?.map((r) => {
            return (
              <div key={r.id} className={styles.tableRow}>
                <p>{r.note}</p>
                <p>{r.relation}</p>
                <p>{r.laps}</p>
                <p>{r.agency}</p>
                <p>{r.vehicle}</p>
                <p>{r.down_payment} €</p>
                <p>{r.amount} €</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default PaymentDetails;
