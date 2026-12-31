import { useState } from "react";
import styles from "./PaymentList.module.scss";
import { useEffect } from "react";
import { api } from "../../api/client";
import PaymentDetails from "./PaymentDetails";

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

const PaymentList = () => {
  const [page, setPage] = useState("");
  const [reports, setReports] = useState([]);
  const [year, setYear] = useState(String(currentYear));
  const [month, setMonth] = useState(String(new Date().getMonth() + 1));
  const [reportId, setReportId] = useState();
  const [response, setResponse] = useState({});
  const [search, setSearch] = useState("");

  useEffect(() => {
    const fetchReports = async () => {
      const params = new URLSearchParams();
      if (year) params.set("year", year);
      if (month) params.set("month", month);
      if (search) params.set("search", search)

      await api
        .get(`/api/payment-driver-reports?${params}`)
        .then((res) => {
          setReports(res);
        })
        .catch((err) => console.log(err));
    };
    fetchReports();
  }, [year, month, response, search]);

  if (!reports) {
    return <h1>Loading...</h1>;
  }

  if (page === "details") {
    return (
      <PaymentDetails
        setPage={setPage}
        year={year}
        month={month}
        reportId={reportId}
        setYear={setYear}
        setMonth={setMonth}
        response={response}
        setResponse={setResponse}
      />
    );
  }

  return (
    <div className={styles.container}>
      <h2 className={styles.h2}>Mjesečni pregled obračuna vozača</h2>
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
      <div>
        <input
          className={styles.select}
          type="text"
          value={search}
          placeholder="Ime ili prezime"
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>
      <div className={styles.tableLayout}>
        <div className={styles.table}>
          <div className={`${styles.tableHead} ${styles.tableRow}`}>
            <p>Vozač</p>
            <p>Ukupno Vožnje</p>
            <p>Akontacija</p>
            <p>Isplaćeno na račun</p>
            <p>Ukupno isplaćeno</p>
            <p>Preostalo</p>
            <p>Napomena</p>
          </div>
          {reports?.map((r) => {
            return (
              <div
                onClick={() => {
                  setReportId(r.id);
                  setPage("details");
                }}
                key={r.id}
                style={{ cursor: "pointer" }}
                className={styles.tableRow}
              >
                <p>
                  {r.driver.first_name} {r.driver.last_name}
                </p>
                <p>{r.total_amount} €</p>
                <p>{r.down_payment} €</p>
                <p>{r.payed_to_driver} €</p>
                <p>{r.total_payed_to_driver} €</p>
                <p>{r.left_to_pay} €</p>
                <p>{r.note}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default PaymentList;
