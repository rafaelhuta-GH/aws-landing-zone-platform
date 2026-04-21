"""WAF (Well-Architected Framework) scoring engine"""

from typing import List, Dict, Any
from src.app.schemas.waf import WAFFinding, WAFScores


class WAFService:
    """Service for computing WAF scores and findings"""

    GREEN_REGIONS = [
        "eu-west-1",
        "eu-central-1",
        "us-west-2",
        "ca-central-1",
    ]

    @staticmethod
    def compute_waf(config: Dict[str, Any]) -> tuple[WAFScores, List[WAFFinding]]:
        """Compute WAF scores and findings from configuration"""
        findings: List[WAFFinding] = []

        # Operational Excellence
        oe_score = WAFService._evaluate_operational_excellence(config, findings)

        # Security
        sec_score = WAFService._evaluate_security(config, findings)

        # Reliability
        rel_score = WAFService._evaluate_reliability(config, findings)

        # Performance Efficiency
        perf_score = WAFService._evaluate_performance(config, findings)

        # Cost Optimization
        cost_score = WAFService._evaluate_cost(config, findings)

        # Sustainability
        sus_score = WAFService._evaluate_sustainability(config, findings)

        total_score = (oe_score + sec_score + rel_score + perf_score + cost_score + sus_score) // 6

        scores = WAFScores(
            oe=oe_score,
            sec=sec_score,
            rel=rel_score,
            perf=perf_score,
            cost=cost_score,
            sus=sus_score,
            total=total_score,
        )

        return scores, findings

    @staticmethod
    def _evaluate_operational_excellence(
        config: Dict[str, Any], findings: List[WAFFinding]
    ) -> int:
        """Evaluate Operational Excellence pillar"""
        score = 100
        log_archive = config.get("log_archive", {})

        if not log_archive.get("enabled"):
            findings.append(
                WAFFinding(
                    id="OE-1",
                    pillar="OE",
                    severity="WARN",
                    title="Log Archive centralizado",
                    detail="Habilita Log Archive para centralizar logs.",
                    fix_available=True,
                )
            )
            score -= 20

        if not log_archive.get("cloud_trail"):
            findings.append(
                WAFFinding(
                    id="OE-2",
                    pillar="OE",
                    severity="WARN",
                    title="CloudTrail habilitado",
                    detail="CloudTrail es esencial para trazabilidad.",
                    fix_available=True,
                )
            )
            score -= 20

        return max(0, score)

    @staticmethod
    def _evaluate_security(config: Dict[str, Any], findings: List[WAFFinding]) -> int:
        """Evaluate Security pillar"""
        score = 100
        audit = config.get("audit", {})

        if not audit.get("enabled"):
            findings.append(
                WAFFinding(
                    id="SEC-1",
                    pillar="SEC",
                    severity="FAIL",
                    title="Cuenta Audit dedicada",
                    detail="Separación de responsabilidades requerida.",
                    fix_available=True,
                )
            )
            score -= 30

        if not audit.get("guard_duty"):
            findings.append(
                WAFFinding(
                    id="SEC-2",
                    pillar="SEC",
                    severity="FAIL",
                    title="GuardDuty habilitado",
                    detail="GuardDuty es crítico para seguridad.",
                    fix_available=True,
                )
            )
            score -= 20

        scps = config.get("scps", {})
        scp_count = sum(1 for v in scps.values() if v)
        if scp_count < 5:
            findings.append(
                WAFFinding(
                    id="SEC-3",
                    pillar="SEC",
                    severity="WARN",
                    title=f"SCPs: {scp_count}/7 habilitadas",
                    detail="Las SCPs son el guardrail más importante de AWS Organizations.",
                    fix_available=True,
                )
            )
            score -= 15

        return max(0, score)

    @staticmethod
    def _evaluate_reliability(config: Dict[str, Any], findings: List[WAFFinding]) -> int:
        """Evaluate Reliability pillar"""
        score = 100
        accounts = config.get("accounts", [])

        if not accounts:
            findings.append(
                WAFFinding(
                    id="REL-1",
                    pillar="REL",
                    severity="FAIL",
                    title="Sin cuentas configuradas",
                    detail="Agrega al menos una cuenta AWS.",
                    fix_available=False,
                )
            )
            return 0

        for i, acc in enumerate(accounts):
            subnets = acc.get("subnets", [])
            azs = set(s.get("availability_zone") for s in subnets)

            if len(azs) < 2:
                findings.append(
                    WAFFinding(
                        id=f"REL-AZ-{i}",
                        pillar="REL",
                        severity="FAIL",
                        title=f'"{acc.get("name", "Cuenta")}: Single-AZ"',
                        detail="Agrega subnets en múltiples AZs.",
                        fix_available=False,
                    )
                )
                score -= 20

        return max(0, score)

    @staticmethod
    def _evaluate_performance(config: Dict[str, Any], findings: List[WAFFinding]) -> int:
        """Evaluate Performance Efficiency pillar"""
        score = 100
        secondary_region = config.get("secondary_region")

        if not secondary_region:
            findings.append(
                WAFFinding(
                    id="PERF-1",
                    pillar="PERF",
                    severity="WARN",
                    title="Multi-región",
                    detail="Sin región secundaria para DR.",
                    fix_available=False,
                )
            )
            score -= 15

        return max(0, score)

    @staticmethod
    def _evaluate_cost(config: Dict[str, Any], findings: List[WAFFinding]) -> int:
        """Evaluate Cost Optimization pillar"""
        score = 100
        accounts = config.get("accounts", [])
        unnamed = sum(1 for a in accounts if not a.get("name", "").strip())

        if unnamed > 0:
            findings.append(
                WAFFinding(
                    id="COST-1",
                    pillar="COST",
                    severity="WARN",
                    title="Naming strategy",
                    detail=f"{unnamed} cuenta(s) sin nombre.",
                    fix_available=False,
                )
            )
            score -= 10

        return max(0, score)

    @staticmethod
    def _evaluate_sustainability(config: Dict[str, Any], findings: List[WAFFinding]) -> int:
        """Evaluate Sustainability pillar"""
        score = 100
        primary_region = config.get("primary_region", "")

        if primary_region not in WAFService.GREEN_REGIONS:
            findings.append(
                WAFFinding(
                    id="SUS-1",
                    pillar="SUS",
                    severity="WARN",
                    title=f"Región {primary_region}",
                    detail="Considera eu-west-1, us-west-2 o eu-central-1.",
                    fix_available=False,
                )
            )
            score -= 10

        return max(0, score)
