import {t} from "@/entrypoints/utils/i18n.ts";
import {openProblemReport} from "@/entrypoints/utils/problemReport.ts";
function Footer() {
    return <footer className="app-footer">
        <button type="button" className="link-button" onClick={() => void openProblemReport()}>
            {t("reportProblemFooter")}
        </button>
    </footer>;
}
export default Footer;
