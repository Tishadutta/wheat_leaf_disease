
import { NextResponse } from "next/server"

export async function POST(req: Request) {
  try {
    const formData = await req.formData()
    const file = formData.get("file")

    if (!(file instanceof File)) {
      return NextResponse.json(
        { error: "Please upload a valid image" },
        { status: 400 }
      )
    }

    const flaskForm = new FormData()
    flaskForm.append("file", file, file.name)

    const flaskUrl =
      process.env.FLASK_API_URL || "http://127.0.0.1:5000"

    const response = await fetch(`${flaskUrl}/predict`, {
      method: "POST",
      body: flaskForm,
      cache: "no-store",
    })

    const data = await response.json()

    if (!response.ok) {
      return NextResponse.json(data, { status: response.status })
    }

    return NextResponse.json(data)

  } catch (error) {
    console.error("Detection API error:", error)

    return NextResponse.json(
      { error: "Unable to connect to disease detection backend" },
      { status: 500 }
    )
  }
}
