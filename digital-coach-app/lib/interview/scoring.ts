import type { IInterview } from "./models";

function categoryScore(score: number | null | undefined): number | null {
    return typeof score === "number" && score >= 0 && score <= 10 ? score : null;
}

export function summarizeScores(interview?: IInterview) {
    const competency = interview?.feedback?.overall_competency;
    const savedStarScore = competency?.star?.score;
    // Older seeded interviews stored STAR on a 100-point scale.
    const star = categoryScore(
        typeof savedStarScore === "number" && savedStarScore > 10 ? savedStarScore / 10 : savedStarScore
    );
    const categories = [
        { name: "STAR Method", score: star },
        { name: "Clarity", score: categoryScore(competency?.clarity?.score) },
        { name: "Confidence", score: categoryScore(competency?.confidence?.score) },
        { name: "Engagement", score: categoryScore(competency?.engagement?.score) },
    ];
    const scored = categories.flatMap(({ name, score }) => score === null ? [] : [{ name, score }]);
    const overall = scored.length === categories.length
        ? Number((scored.reduce((total, category) => total + category.score, 0) * 2.5).toFixed(2))
        : null;

    return { categories, scored, overall };
}
