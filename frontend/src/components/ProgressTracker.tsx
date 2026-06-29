import React, { useState, useEffect } from 'react'

interface ProgressStep {
  message: string
  completed: boolean
}

function ProgressTracker() {
  const [steps, setSteps] = useState<ProgressStep[]>([
    { message: 'Connecting to AWS...', completed: false },
    { message: 'Scanning EC2 instances...', completed: false },
    { message: 'Scanning EBS volumes, Elastic IPs, and RDS...', completed: false },
    { message: 'Analyzing costs with AI...', completed: false },
    { message: 'Storing results...', completed: false },
  ])

  useEffect(() => {
    // Simulate progress updates
    const intervals: NodeJS.Timeout[] = []

    steps.forEach((step, index) => {
      if (!step.completed) {
        const timeout = setTimeout(() => {
          setSteps((prev) => {
            const updated = [...prev]
            updated[index].completed = true
            return updated
          })
        }, (index + 1) * 1500)
        intervals.push(timeout)
      }
    })

    return () => {
      intervals.forEach(clearTimeout)
    }
  }, [steps])

  return (
    <div className="bg-slate-800 rounded-lg shadow-xl p-8 mb-8 border border-slate-700">
      <h2 className="text-2xl font-bold mb-6">Analysis Progress</h2>

      <div className="space-y-4">
        {steps.map((step, index) => (
          <div key={index} className="flex items-center gap-4">
            <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
              step.completed
                ? 'bg-green-500 text-white'
                : 'bg-slate-700 text-gray-400 animate-spin'
            }`}>
              {step.completed ? (
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              ) : (
                '⏳'
              )}
            </div>
            <span className={`text-lg ${step.completed ? 'text-green-400' : 'text-gray-300'}`}>
              {step.message}
            </span>
          </div>
        ))}
      </div>

      <div className="mt-8 p-4 bg-slate-700 rounded-lg">
        <p className="text-gray-400 text-sm">
          This may take a few minutes. We're scanning your AWS resources and analyzing them with AI...
        </p>
      </div>
    </div>
  )
}

export default ProgressTracker
