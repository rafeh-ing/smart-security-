from payload_engine.services.run_service import RunService
from payload_engine.services.analysis_service import AnalysisService
from payload_engine.services.verification_service import VerificationService
from payload_engine.services.report_service import ReportService


class AnalyzePipeline:

    @staticmethod
    def analyze(scan_file):

        # Create run folder
        run, run_path = RunService.create()

        # Save original scan
        RunService.copy_file(
            scan_file,
            run_path,
            "scan.json",
        )

        # Analyze alerts
        analysis = AnalysisService.analyze(
            scan_file
        )

        RunService.save_json(
            run_path,
            "analysis.json",
            analysis,
        )

        # Verification
        verification = VerificationService.verify(
            analysis
        )

        RunService.save_json(
            run_path,
            "verification.json",
            verification,
        )

        # Report
        report = ReportService.generate(
            verification
        )

        RunService.save_json(
            run_path,
            "report.json",
            report,
        )

        # Metadata
        RunService.save_metadata(
            run_path,
            run=run,
            source="analysis",
            alerts=len(verification),
        )

        return {
            "run": run,
            "path": str(run_path),
            "analysis": analysis,
            "verification": verification,
            "report": report,
        }
