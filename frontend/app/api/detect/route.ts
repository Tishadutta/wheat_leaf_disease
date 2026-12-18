
import { NextResponse } from "next/server";
import { getCloudflareContext } from "@opennextjs/cloudflare";

export async function POST(req: Request) {
  try {
    const formData = await req.formData();
    const file = formData.get("file");

    if (!(file instanceof File)) {
      return NextResponse.json(
        { error: "Please upload a valid image" },
        { status: 400 }
      );
    }

    const { env } = getCloudflareContext();
    const flaskUrl =
  (env as { FLASK_API_URL?: string }).FLASK_API_URL ||
  process.env.FLASK_API_URL ||
  "https://wheat-leaf-disease.onrender.com";

    if (!flaskUrl) {
      throw new Error("FLASK_API_URL is missing from Cloudflare runtime variables");
    }

    const flaskForm = new FormData();
    flaskForm.append("file", file, file.name);

    console.log("Connecting to Flask backend:", flaskUrl);

    const response = await fetch(
      `${flaskUrl.replace(/\/$/, "")}/predict`,
      {
        method: "POST",
        body: flaskForm,
        cache: "no-store",
      }
    );

    const responseText = await response.text();

    let data;
    try {
      data = JSON.parse(responseText);
    } catch {
      console.error("Backend returned non-JSON:", response.status, responseText);
      return NextResponse.json(
        {
          error: "Backend returned an invalid response",
          details: responseText.slice(0, 300),
        },
        { status: 502 }
      );
    }

    return NextResponse.json(data, { status: response.status });

  } catch (error) {
    console.error("Detection API error:", error);

    return NextResponse.json(
      {
        error: "Unable to connect to disease detection backend",
        details: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 500 }
    );
  }
}
